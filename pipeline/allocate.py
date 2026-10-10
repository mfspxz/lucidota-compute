"""PIPE-004 -- Allocator: tiered Assign + Schedule + quota math.

Minimal-pipeline allocator (SPEC 12-implementation-backlog.md BATCH-1 TASK 3).
Deterministic operations only: Assign, Schedule, Reserve/Release/Reconcile/Sweep.
No model calls, no prompt authoring, no semantic judgment.

Canonical contracts (03-schemas.md):
  - lucidota-sched/1#worker-assignment-envelope (sec 21), tier in {1,2,3}
  - lucidota-sched/1#quota-pool / lucidota-sched/1#quota-reservation (sec 5)
  - i64 integer contract (sec 0.2); governor REASON_CODES (compute/governor.py)

Quota math policy:
  - Pools are seeded from MEASURED values only (f8). TPM/concurrency are
    UNMEASURED -- symbolic, never invented: any request that needs TPM or
    concurrency gating is refused with NO_MEASURED_EVIDENCE.
  - ai-router lane caps are DECLARED_ONLY -- never seeded as capacity.
  - Reservation is atomic (threading.Lock), TTL 120s, append-only JSONL log
    (kill-and-replay recovery via QuotaCoordinator.replay_log).
  - Every allocation consults govern_fn (allocator proposes, governor disposes).
    govern_fn is injectable: stub at lane time; production wiring to
    governor.govern() comes later (see GOVERN_FN_CONTRACT below).

GOVERN_FN_CONTRACT:
  govern_fn(proposal: dict) -> dict
    proposal: {"task_id", "tier", "unit_ref", "provider", "model",
               "pool_id", "units"}
    returns:  {"allowed": bool, "governor_receipt_ref": str,
               "reason_code": str | None}
    - allowed=True  -> governor_receipt_ref MUST be non-empty; the allocation
      cites it (acceptance: every allocation carries a governor receipt).
    - allowed=False -> reason_code MUST be a governor.py REASON_CODES member;
      no allocation is emitted (a Refusal is recorded instead).
    - govern_fn raising -> treated as denial (fail-closed), reason UNAVAILABLE.
  Production adapter (later): build governor.TaskFeatures from the proposal,
  call governor.govern(task, proposer="pipeline-allocator"), map the returned
  {"decision","receipt","governance"} to this shape.
"""

from __future__ import annotations

import hashlib
import json
import os
import secrets
import threading
from datetime import datetime, timezone
from pathlib import Path

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

SCHEMA_NS = "lucidota-sched/1"
ASSIGNMENT_SCHEMA = "lucidota-sched/1#worker-assignment-envelope"
RESERVATION_SCHEMA = "lucidota-sched/1#quota-reservation"
POOL_SCHEMA = "lucidota-sched/1#quota-pool"

TIERS = (1, 2, 3)  # N=3 fixed; no fourth tier. Tier 1 is the TOP.
RESERVATION_TTL_S = 120

#: LOW W7-B 2026-10-10: per-claimant fairness. At most FAIR_MAX_RESERVES
#: reserves per (pool_id, task_id) per FAIR_WINDOW_S; excess is refused
#: with FAIRNESS_LIMIT. Sized far above legitimate use: the driver's
#: retry loop is bounded by max_attempts per unit (default 3), while the
#: demonstrated attack loop reserves 1/min indefinitely.
FAIR_WINDOW_S = 600.0
FAIR_MAX_RESERVES = 10

#: LOW wave10 FAIRNESS_LIMIT-rotation (batch 7, cycle 21): concurrent
#: active holds per (pool_id, task_id). A task never legitimately holds
#: more than 1-2 concurrent reservations (the driver dispatches
#: sequentially per task; retries are idempotency-deduped, never
#: double-held). Sized with slack for release-timing overlap across
#: concurrent driver processes. This bounds single-identity stacking;
#: it does not close rotation across task_ids (see the reserve-path
#: comment -- the allocator has no per-claimant identity in its
#: protocol, so that residual is documented, not pretended away).
FAIR_MAX_ACTIVE_PER_TASK = 4

I64_MIN = -(2 ** 63)
I64_MAX = 2 ** 63 - 1

#: Sentinel for quota dimensions that were never measured (TPM in/out,
#: concurrency). Symbolic only -- never a number, never used in arithmetic.
UNMEASURED = "UNMEASURED"

#: Governor reason codes (verbatim from compute/governor.py REASON_CODES),
#: plus FAIRNESS_LIMIT (pipeline-local, not governor-verbatim: per-claimant
#: reserve rate cap, LOW W7-B 2026-10-10).
REASON_CODES = (
    "HARD_CONSTRAINT",
    "BUDGET_EXCEEDED",
    "INSUFFICIENT_CAPABILITY",
    "LOW_EXPECTED_UTILITY",
    "LATENCY_VIOLATION",
    "AUTHORITY_VIOLATION",
    "INSUFFICIENT_VERIFICATION",
    "UNAVAILABLE",
    "STRATEGIC_RESOURCE_RESERVED",
    "NO_MEASURED_EVIDENCE",
    "FAIRNESS_LIMIT",
    "UNMAPPED_REASON",
)

#: Reservation states (03-schemas.md sec 5b). Terminal: consumed|released|expired.
RESERVATION_STATES = ("reserved", "consumed", "released", "expired")

#: Default deterministic provider plan: tier -> (provider, model, pool_id).
#: T3/T2 (max parallelism) -> NVIDIA; T1 (full context) -> Gemini.
#: Lane-time default; operator-overridable via the provider_plan argument.
DEFAULT_PROVIDER_PLAN = {
    3: {"provider": "nvidia", "model": "nvidia-nim", "pool_id": None},  # filled by seed
    2: {"provider": "nvidia", "model": "nvidia-nim", "pool_id": None},
    1: {"provider": "gemini", "model": "gemini-direct", "pool_id": None},
}

_DEFAULT_LOG = Path(__file__).parent / "pipeline-reservations.jsonl"


# ---------------------------------------------------------------------------
# Errors
# ---------------------------------------------------------------------------

class AllocatorError(ValueError):
    """Base error for allocator contract violations."""


class NumericContractViolation(AllocatorError):
    """An integer field violated the i64 contract (03-schemas.md sec 0.2)."""


class TierViolation(AllocatorError):
    """A tier outside {1,2,3} was supplied -- there is no fourth tier."""


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------

def _i64(value, field: str) -> int:
    """Enforce the i64 contract: no bools, no floats, range-checked."""
    if isinstance(value, bool) or not isinstance(value, int):
        raise NumericContractViolation(
            f"NUMERIC_CONTRACT_VIOLATION: {field} must be i64, got {type(value).__name__}"
        )
    if not (I64_MIN <= value <= I64_MAX):
        raise NumericContractViolation(
            f"NUMERIC_CONTRACT_VIOLATION: {field}={value} outside i64 range"
        )
    return value


def _new_id(prefix: str) -> str:
    return f"{prefix}-{secrets.token_hex(6)}"


def _stable_task_id(assignment_id: str) -> str:
    """Task identity is stable across attempts (sec 0.3): derive from the
    assignment id deterministically."""
    digest = hashlib.sha256(assignment_id.encode("utf-8")).hexdigest()[:12]
    return f"task-{digest}"


def _idempotency_key(pool_id: str, task_id: str, tier: int, units: int) -> str:
    """Deterministic idempotency key for the reserve path (RT5-R1).

    Same logical allocation (same pool, task, tier, units) -> same key, so
    at-least-once delivery of an assignment resolves to ONE reservation.
    Distinct tasks hash to distinct keys: the double-spend refusal for
    distinct task_ids is unaffected.
    """
    raw = f"{pool_id}|{task_id}|{tier}|{units}"
    return "idem-" + hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]


def _utc_now(now_fn=None) -> datetime:
    """now_fn seam with a validated contract (C15-003).

    now_fn must return a datetime: naive is assumed UTC (consistent with
    _iso); anything else is a plain AllocatorError at the seam, never a
    raw TypeError downstream in TTL comparisons.
    """
    if now_fn is None:
        return datetime.now(timezone.utc)
    now = now_fn()
    if not isinstance(now, datetime):
        raise AllocatorError(
            f"now_fn must return a datetime, got {type(now).__name__}")
    if now.tzinfo is None:
        now = now.replace(tzinfo=timezone.utc)
    return now


def _iso(dt: datetime) -> str:
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def _pool_id_for(name: str) -> str:
    return "pool-" + hashlib.sha256(name.encode("utf-8")).hexdigest()[:12]


# Provider-id normalization (red-team 8E): adapters identify as
# "gemini-direct"/"deepseek"; the quota plan uses "nvidia"/"gemini"/
# "deepseek". This table is the single translation point between the
# adapter namespace and the quota namespace. Unknown ids fail closed.
PROVIDER_CANON = {
    "nvidia": "nvidia",
    "nvidia-nim": "nvidia",
    "gemini": "gemini",
    "gemini-direct": "gemini",
    "deepseek": "deepseek",
    "deepseek-flash": "deepseek",
}


def canonical_provider(provider: str) -> str:
    """Canonical quota-plan provider for an adapter/CLI provider id."""
    try:
        return PROVIDER_CANON[provider]
    except (KeyError, TypeError):
        raise AllocatorError(
            f"unknown provider {provider!r}: expected one of "
            f"{sorted(PROVIDER_CANON)}")


def pool_id_for_provider(provider: str) -> str:
    """Deterministic pool id for a (possibly aliased) provider id."""
    return _pool_id_for(f"{canonical_provider(provider)}-rpm")


def _check_tier(tier) -> int:
    _i64(tier, "tier")
    if tier not in TIERS:
        raise TierViolation(f"tier={tier} rejected: tier must be one of {TIERS}")
    return tier


# ---------------------------------------------------------------------------
# Quota pools (seeded from MEASURED values only)
# ---------------------------------------------------------------------------

def seed_pools() -> dict:
    """Seed quota pools from measured values (f8).

    - NVIDIA: rpm_ceiling=39, provenance="policy" (nvidia_rpm.py DEFAULT_RPM is
      the operator pacing directive; the provider's true limit is UNVERIFIED).
    - Gemini: rpm_ceiling=10, provenance="measured" (probe: 5 rapid calls @2s
      -> 4x200 then 503; brochure 15 disproven on the wire).
    - DeepSeek: rpm_ceiling=6, provenance="adapter-policy" (the
      DeepSeekDirectAdapter paces at <=6 RPM; provider RPM/TPM ceilings
      are UNKNOWN, so the pool mirrors the adapter's own conservative
      pacing -- red-team 8E: the pool must exist for quota to be
      attributable when the DeepSeek adapter is injected).
    - TPM in/out and concurrency: UNMEASURED (UF-007) -- symbolic, never numbers.
    - ai-router lane caps: DECLARED_ONLY (UF-009) -- not seeded as capacity.
    """
    nvidia_id = _pool_id_for("nvidia-rpm")
    gemini_id = _pool_id_for("gemini-rpm")
    deepseek_id = _pool_id_for("deepseek-rpm")
    pools = {
        nvidia_id: {
            "schema": POOL_SCHEMA,
            "pool_id": nvidia_id,
            "profile_id": "nvidia-nim-hosted",
            "window_kind": "rate-1m",
            "limit": 39,
            "limit_provenance": "policy",
            "held": 0,
            "consumed": 0,
            "tpm_in_limit": UNMEASURED,
            "tpm_out_limit": UNMEASURED,
            "concurrency_limit": UNMEASURED,
        },
        gemini_id: {
            "schema": POOL_SCHEMA,
            "pool_id": gemini_id,
            "profile_id": "gemini-direct",
            "window_kind": "rate-1m",
            "limit": 10,
            "limit_provenance": "measured",
            "held": 0,
            "consumed": 0,
            "tpm_in_limit": UNMEASURED,
            "tpm_out_limit": UNMEASURED,
            "concurrency_limit": UNMEASURED,
        },
        deepseek_id: {
            "schema": POOL_SCHEMA,
            "pool_id": deepseek_id,
            "profile_id": "deepseek-direct",
            "window_kind": "rate-1m",
            "limit": 6,
            "limit_provenance": "adapter-policy",
            "held": 0,
            "consumed": 0,
            "tpm_in_limit": UNMEASURED,
            "tpm_out_limit": UNMEASURED,
            "concurrency_limit": UNMEASURED,
        },
    }
    plan = {t: dict(v) for t, v in DEFAULT_PROVIDER_PLAN.items()}
    plan[3]["pool_id"] = nvidia_id
    plan[2]["pool_id"] = nvidia_id
    plan[1]["pool_id"] = gemini_id
    return {"pools": pools, "default_provider_plan": plan}


# ---------------------------------------------------------------------------
# Quota coordinator: atomic reserve/release/reconcile/sweep + append-only log
# ---------------------------------------------------------------------------

class QuotaCoordinator:
    """Owns quota pools and reservations. All mutations under one lock:
    reserve() is atomic -- held+units <= limit is checked and applied as one
    critical section, so 32 concurrent reservers cannot double-spend.

    Every mutation (and every refusal) is appended to a JSONL log; replay_log()
    rebuilds pool accounting after a crash (kill-and-replay).
    """

    def __init__(self, pools=None, log_path=None, now_fn=None):
        seed = seed_pools()
        self.pools = dict(seed["pools"]) if pools is None else dict(pools)
        self.default_provider_plan = seed["default_provider_plan"]
        self.reservations: dict[str, dict] = {}
        # Idempotency index: idempotency_key -> reservation_id. A second
        # reserve() with a key that already resolved returns the EXISTING
        # reservation record -- never mints a second one, never spends
        # quota twice (RT5-R1: at-least-once delivery is single-spend).
        self._idempotency: dict[str, str] = {}
        self._lock = threading.Lock()
        self._log_path = Path(log_path) if log_path else _DEFAULT_LOG
        self._now_fn = now_fn
        # LOW W7-B 2026-10-10: per-claimant fairness ledger.
        # (pool_id, task_id) -> [reserve epoch timestamps, pruned to the
        # fairness window]. J-014's TTL sweep kills fire-and-forget
        # bricking, but a release+re-reserve loop (1/min measured) can
        # still deny a legitimate claimant under contention.
        self._fair_log: dict[tuple[str, str], list[float]] = {}
        #: Anomalies observed by the last replay_log() into this coordinator
        #: (corrupt lines skipped, unknown events, unknown pools, missing
        #: log). Fresh coordinators have none. Replay never fails silently:
        #: anything it could not apply deterministically is listed here.
        self.replay_anomalies: list[str] = []

    # -- log -------------------------------------------------------------
    def _append_log(self, record: dict) -> None:
        self._log_path.parent.mkdir(parents=True, exist_ok=True)
        line = json.dumps(record, sort_keys=True, separators=(",", ":"))
        with open(self._log_path, "a", encoding="utf-8") as fh:
            fh.write(line + "\n")
            fh.flush()
            os.fsync(fh.fileno())

    def snapshot(self) -> dict:
        """quota_snapshot for allocation records: per-pool {limit, held, consumed}."""
        with self._lock:
            return {
                pid: {"limit": p["limit"], "held": p["held"], "consumed": p["consumed"]}
                for pid, p in self.pools.items()
            }

    # -- reserve ---------------------------------------------------------
    def reserve(self, pool_id: str, req: dict, kind: str = "rpm") -> dict:
        """reserve(pool_id, req) -> Reservation | Refusal.

        req: {"task_id", "attempt_id", "units" (>=1, default 1),
              "minter" (default "allocator"),
              "idempotency_key" (optional str)}.
        kind: "rpm" only. Any other kind (tpm/concurrency) is refused with
        NO_MEASURED_EVIDENCE -- TPM/concurrency were never measured (UF-007).

        Idempotency (RT5-R1): when req carries a non-empty string
        idempotency_key that already resolved to a reservation, the EXISTING
        reservation record is returned unchanged -- no new reservation is
        minted and no quota is spent. This holds for terminal reservations
        too (consumed/released/expired): repeating the same logical operation
        never re-spends. A caller that wants a NEW reservation must use a new
        key. Requests without a key keep the old behavior exactly.
        """
        now = _utc_now(self._now_fn)
        if kind != "rpm":
            return self._refuse(
                pool_id, req, "NO_MEASURED_EVIDENCE",
                f"kind={kind} unmeasured (UF-007): TPM/concurrency are symbolic, never invented",
                now,
            )
        with self._lock:
            # HIGH J-014 2026-10-10: enforce the reservation TTL on the
            # reserve path. sweep_expired() had zero production callers,
            # so one hostile reserve bricked the pool until process
            # restart. Amortized sweep here (same lock; the inner
            # variant avoids re-acquiring the non-reentrant lock).
            self._sweep_expired_locked()
            # PH-C1-004: a non-string pool_id (None is the common case, but
            # also unhashable junk) fails closed as UNAVAILABLE instead of
            # escaping TypeError from the dict lookup.
            if not isinstance(pool_id, str):
                return self._refuse(pool_id, req, "UNAVAILABLE",
                                    f"unknown pool_id={pool_id!r}", now)
            pool = self.pools.get(pool_id)
            if pool is None:
                return self._refuse(pool_id, req, "UNAVAILABLE",
                                    f"unknown pool_id={pool_id}", now)
            # PH-C1-003: a non-dict req (None, list, ...) fails closed as
            # HARD_CONSTRAINT instead of escaping AttributeError on .get.
            if not isinstance(req, dict):
                return self._refuse(pool_id, req, "HARD_CONSTRAINT",
                                    f"req must be a dict, got "
                                    f"{type(req).__name__}", now)
            try:
                units = _i64(req.get("units", 1), "units")
            except NumericContractViolation as exc:
                return self._refuse(pool_id, req, "HARD_CONSTRAINT", str(exc), now)
            if units < 1:
                return self._refuse(pool_id, req, "HARD_CONSTRAINT",
                                    f"units={units} must be >= 1", now)
            minter = req.get("minter", "allocator")
            if not isinstance(minter, str) or minter.lower().startswith("worker"):
                # sec 5: reservations are minted only by the governor/quota
                # coordinator. The check is case-insensitive and rejects
                # non-string minters: "Worker"/"WORKER"/None/123 are not the
                # quota coordinator either.
                return self._refuse(pool_id, req, "AUTHORITY_VIOLATION",
                                    f"minter={minter!r} is not the quota coordinator", now)
            idem_key = req.get("idempotency_key")
            if isinstance(idem_key, str) and idem_key:
                existing_id = self._idempotency.get(idem_key)
                if existing_id is not None:
                    existing = self.reservations.get(existing_id)
                    if existing is not None:
                        # Duplicate delivery of the same logical operation:
                        # return the recorded outcome, spend nothing.
                        self._append_log({"event": "deduped",
                                          "idempotency_key": idem_key,
                                          "reservation_id": existing_id,
                                          "state": existing["state"]})
                        return existing
            if pool["held"] + units > pool["limit"]:
                return self._refuse(
                    pool_id, req, "BUDGET_EXCEEDED",
                    f"held={pool['held']}+units={units} exceeds limit={pool['limit']}",
                    now,
                )
            # LOW W7-B 2026-10-10: per-claimant fairness. The TTL sweep
            # (J-014) kills fire-and-forget bricking, but a
            # release+re-reserve loop (1/min measured, 4/4 denial under
            # contention) still works. Cap reserves per (pool, task_id)
            # per window; the attacker's 11th reserve in 600s gets a
            # named FAIRNESS_LIMIT refusal instead of the pool.
            fair_key = (pool_id, str(req.get("task_id", "")))
            fair_now = now.timestamp()
            seen = [t for t in self._fair_log.get(fair_key, [])
                    if fair_now - t <= FAIR_WINDOW_S]
            if len(seen) >= FAIR_MAX_RESERVES:
                return self._refuse(
                    pool_id, req, "FAIRNESS_LIMIT",
                    f"task {req.get('task_id', '')!r} exceeded "
                    f"{FAIR_MAX_RESERVES} reserves per "
                    f"{int(FAIR_WINDOW_S)}s (fair share)",
                    now,
                )
            seen.append(fair_now)
            self._fair_log[fair_key] = seen
            if len(self._fair_log) > 1024:
                # Cheap global prune: drop keys with no in-window
                # reserves so the ledger cannot grow without bound.
                self._fair_log = {
                    k: v for k, v in self._fair_log.items()
                    if any(fair_now - t <= FAIR_WINDOW_S for t in v)}
            # LOW wave10 FAIRNESS_LIMIT-rotation (batch 7, cycle 21):
            # the rate cap above killed the cheap single-identity
            # release+re-reserve loop, but rotating task_ids (one goal
            # per identity) still exhausts the pool inside 120s TTL
            # windows -- the allocator's protocol has no per-claimant
            # identity (minter is constant "pipeline-driver"; task_id
            # is per-goal by design), so no per-identity key can close
            # rotation without breaking legitimate large work orders.
            # What IS enforceable: a single task_id never needs
            # concurrent active holds (sequential dispatch per task;
            # retries dedupe by idempotency key). Cap them; the sweep
            # above already marked expired holds, so "reserved" here
            # means live. Honest residual: cross-task_id rotation stays
            # possible, bounded by the 120s TTL, MAX_GOALS=500, and pool
            # limits; true per-claimant fairness needs claimant identity
            # in the reservation protocol (a protocol change, not a
            # cap tweak).
            _active = sum(
                1 for _r in self.reservations.values()
                if _r.get("pool_id") == pool_id
                and str(_r.get("task_id", "")) == str(req.get("task_id", ""))
                and _r.get("state") == "reserved")
            if _active >= FAIR_MAX_ACTIVE_PER_TASK:
                return self._refuse(
                    pool_id, req, "FAIRNESS_LIMIT",
                    f"task {req.get('task_id', '')!r} holds {_active} "
                    f"concurrent reservations (max "
                    f"{FAIR_MAX_ACTIVE_PER_TASK})",
                    now,
                )
            reservation = {
                "schema": RESERVATION_SCHEMA,
                "reservation_id": _new_id("rsv"),
                "pool_id": pool_id,
                "task_id": req.get("task_id", ""),
                "attempt_id": req.get("attempt_id", ""),
                "units": units,
                "state": "reserved",
                "idempotency_key": idem_key if isinstance(idem_key, str) and idem_key else "",
                "expires_ts": _iso(
                    datetime.fromtimestamp(now.timestamp() + RESERVATION_TTL_S,
                                           tz=timezone.utc)
                ),
            }
            pool["held"] += units
            self.reservations[reservation["reservation_id"]] = reservation
            if reservation["idempotency_key"]:
                self._idempotency[reservation["idempotency_key"]] = reservation["reservation_id"]
            self._append_log({"event": "reserved", **reservation})
            return reservation

    def _refuse(self, pool_id, req, code: str, detail: str, now) -> dict:
        refusal = {
            "refused": True,
            "pool_id": pool_id,
            "task_id": req.get("task_id", "") if isinstance(req, dict) else "",
            "reason_code": code if code in REASON_CODES else "UNMAPPED_REASON",
            "detail": detail,
            "decided_at": _iso(now),
        }
        self._append_log({"event": "refused", **refusal})
        return refusal

    # -- release / reconcile / sweep -------------------------------------
    def release(self, reservation_id: str) -> bool:
        """reserved -> released. Returns False if not in reserved state."""
        with self._lock:
            r = self.reservations.get(reservation_id)
            if r is None or r["state"] != "reserved":
                return False
            pool = self.pools[r["pool_id"]]
            pool["held"] -= r["units"]
            r["state"] = "released"
            self._append_log({"event": "released",
                              "reservation_id": reservation_id})
            return True

    def reconcile(self, reservation_id: str, actual_units) -> dict | None:
        """reserved -> consumed. Reconciles reserved units against measured
        actual usage; returns the updated reservation, or None if not reserved."""
        actual_units = _i64(actual_units, "actual_units")
        if actual_units < 0:
            raise NumericContractViolation(
                f"NUMERIC_CONTRACT_VIOLATION: actual_units={actual_units} must be >= 0"
            )
        with self._lock:
            r = self.reservations.get(reservation_id)
            if r is None or r["state"] != "reserved":
                return None
            pool = self.pools[r["pool_id"]]
            pool["held"] -= r["units"]
            pool["consumed"] += actual_units
            r["state"] = "consumed"
            r["actual_units"] = actual_units
            self._append_log({"event": "consumed",
                              "reservation_id": reservation_id,
                              "actual_units": actual_units})
            return r

    def sweep_expired(self) -> list[str]:
        """reserved past expires_ts -> expired. Returns expired ids."""
        with self._lock:
            return self._sweep_expired_locked()

    def _sweep_expired_locked(self) -> list[str]:
        """Inner sweep; caller must hold self._lock (threading.Lock, not
        re-entrant). Split out so reserve() can enforce the TTL on the
        reserve path without deadlocking (HIGH J-014 2026-10-10)."""
        now = _utc_now(self._now_fn)
        expired = []
        for rid, r in self.reservations.items():
            if r["state"] != "reserved":
                continue
            exp = datetime.fromisoformat(r["expires_ts"].replace("Z", "+00:00"))
            if exp <= now:
                pool = self.pools[r["pool_id"]]
                pool["held"] -= r["units"]
                r["state"] = "expired"
                expired.append(rid)
                self._append_log({"event": "expired", "reservation_id": rid})
        return expired

    # -- crash recovery ---------------------------------------------------
    @classmethod
    def replay_log(cls, log_path, now_fn=None) -> "QuotaCoordinator":
        """Rebuild pool accounting from the append-only log (kill-and-replay).

        Terminal reservations (consumed/released/expired) free their held
        units; only still-reserved reservations hold capacity. A reserved
        reservation whose expires_ts has already passed under now_fn is
        rebuilt as "expired" (never re-held): replay accounts for TTL, it
        does not resurrect dead holds.

        Fail-closed, never silent (RT4B): a torn or corrupt line (a kill can
        only tear the TAIL of an append-only log; multi-writer interleaving
        can tear anywhere) is SKIPPED and recorded in replay_anomalies --
        never half-applied, never a crash. Structurally malformed events
        (missing keys, bad types), unknown pools, and unknown event names
        are likewise skipped-and-counted. A missing log file is treated as
        a fresh start and flagged. replay_log is read-only: it never writes
        to the log, so double replay is a no-op by construction.
        """
        coord = cls(pools={}, log_path=log_path, now_fn=now_fn)
        anomalies: list[str] = []
        path = Path(log_path)
        if not path.exists():
            seed = seed_pools()
            coord.pools = dict(seed["pools"])
            anomalies.append(f"log missing: {path} treated as fresh start")
            coord.replay_anomalies = anomalies
            return coord
        seed = seed_pools()["pools"]
        pools: dict[str, dict] = {}
        reservations: dict[str, dict] = {}

        def _bad_event(line_no: int, why: str) -> None:
            anomalies.append(f"line {line_no}: {why} -- skipped")

        def _is_i64(v) -> bool:
            return isinstance(v, int) and not isinstance(v, bool)

        with open(path, encoding="utf-8") as fh:
            for line_no, line in enumerate(fh, 1):
                stripped = line.strip()
                if not stripped:
                    continue
                try:
                    rec = json.loads(stripped)
                except (json.JSONDecodeError, RecursionError):
                    # Torn tail (kill mid-append), corrupt line, or hostile
                    # 100k-deep nesting (C17-001): drop the entry, never
                    # half-apply it. Fail direction is
                    # fail-closed for a torn "released" (hold stays) and
                    # capacity-undercounting for a torn "reserved" (the
                    # reservation was never durably confirmed); both are
                    # recorded here, never silent.
                    _bad_event(line_no, "torn/corrupt JSON")
                    continue
                if not isinstance(rec, dict):
                    _bad_event(line_no, "non-object record")
                    continue
                event = rec.get("event")
                if event == "reserved":
                    rid = rec.get("reservation_id")
                    pid = rec.get("pool_id")
                    units = rec.get("units")
                    state = rec.get("state", "reserved")
                    if (not isinstance(rid, str) or not rid
                            or not isinstance(pid, str) or not pid
                            or not _is_i64(units) or units < 0
                            or state not in RESERVATION_STATES):
                        _bad_event(line_no, "malformed reserved event")
                        continue
                    if pid not in seed:
                        _bad_event(line_no,
                                   f"reserved event for unknown pool {pid!r}")
                        continue
                    reservations[rid] = dict(rec)
                elif event in ("released", "consumed", "expired"):
                    rid = rec.get("reservation_id")
                    if not isinstance(rid, str) or not rid:
                        _bad_event(line_no, f"malformed {event} event")
                        continue
                    if event == "consumed":
                        au = rec.get("actual_units", 0)
                        if not _is_i64(au) or au < 0:
                            _bad_event(line_no,
                                       "consumed event with bad actual_units")
                            continue
                    if rid in reservations:
                        reservations[rid]["state"] = event
                        if event == "consumed":
                            reservations[rid]["actual_units"] = rec.get(
                                "actual_units", 0)
                elif event in ("refused", "deduped"):
                    continue  # routine, create no reservations
                else:
                    _bad_event(line_no, f"unknown event {event!r}")

        now = _utc_now(now_fn)
        for pid, p in seed.items():
            pools[pid] = dict(p)
            pools[pid]["held"] = 0
            pools[pid]["consumed"] = 0
        for rid, r in reservations.items():
            if r["state"] == "reserved":
                # TTL is accounted at replay: an in-flight hold whose TTL
                # already elapsed is expired, not re-held (RT4B-002).
                try:
                    exp = datetime.fromisoformat(
                        r["expires_ts"].replace("Z", "+00:00"))
                    if exp.tzinfo is None:
                        exp = exp.replace(tzinfo=timezone.utc)
                except (ValueError, AttributeError, KeyError):
                    anomalies.append(
                        f"reservation {rid}: bad expires_ts -- kept reserved")
                else:
                    if exp <= now:
                        r["state"] = "expired"
            pool = pools[r["pool_id"]]
            if r["state"] == "reserved":
                pool["held"] += r["units"]
            elif r["state"] == "consumed":
                au = r.get("actual_units", r["units"])
                if not _is_i64(au) or au < 0:
                    anomalies.append(
                        f"reservation {rid}: bad stored actual_units -- "
                        f"used reserved units")
                    au = r["units"]
                pool["consumed"] += au
            key = r.get("idempotency_key", "")
            if isinstance(key, str) and key:
                # Rebuild the idempotency index for live AND terminal
                # reservations: repeating a resolved key never re-spends,
                # even across a crash. "deduped" events create no
                # reservations and are ignored here.
                coord._idempotency[key] = r["reservation_id"]
        coord.pools = pools
        coord.reservations = reservations
        coord.replay_anomalies = anomalies
        return coord


# Module-level default coordinator (lazy) backing the pinned function names.
_default_coordinator: QuotaCoordinator | None = None
_default_lock = threading.Lock()


def _default() -> QuotaCoordinator:
    global _default_coordinator
    with _default_lock:
        if _default_coordinator is None:
            _default_coordinator = QuotaCoordinator()
        return _default_coordinator


def reserve(pool_id: str, req: dict) -> dict:
    """reserve(pool_id, req) -> Reservation | Refusal (module-level)."""
    return _default().reserve(pool_id, req)


def release(reservation_id: str) -> bool:
    """release(id): reserved -> released."""
    return _default().release(reservation_id)


def reconcile(reservation_id: str, actual_units) -> dict | None:
    """reconcile(id, actual): reserved -> consumed with measured actuals."""
    return _default().reconcile(reservation_id, actual_units)


def sweep_expired() -> list[str]:
    """sweep_expired(): reserved past TTL -> expired."""
    return _default().sweep_expired()


# ---------------------------------------------------------------------------
# T1 kit assembly (allocator-owned; never a worker)
# ---------------------------------------------------------------------------

def assemble_t1_kit(typed_work_order: dict, t2_result_refs: list,
                    evidence_refs: list, specs_ref: str, constraints_ref: str,
                    *, run_id: str, completion_condition: str | None = None,
                    envelope_id: str | None = None) -> dict:
    """Assemble the Tier-1 full-context kit. The allocator builds it from the
    typed work order + Tier-2 results + evidence; a worker never does.

    typed_work_order: {"work_order_id", "objective", "goals": [{"n","title",...}]}.
    Returns a lucidota-sched/1#worker-assignment-envelope with tier=1, carrying
    the ENTIRE checklist (context_scope.full_checklist), objective, specs and
    constraints refs, Tier-2 result refs, and evidence refs (sec 21).
    """
    wo_id = typed_work_order.get("work_order_id", "")
    objective = typed_work_order.get("objective", "")
    goals = typed_work_order.get("goals", [])
    full_checklist = [f"{g.get('n')}: {g.get('title', '')}" for g in goals]
    if completion_condition is None:
        completion_condition = "checklist exhausted + evidence bound"
    if len(completion_condition) > 512:
        raise AllocatorError("completion_condition exceeds 512 chars")
    for ref in list(t2_result_refs) + list(evidence_refs):
        if not isinstance(ref, str) or not ref:
            raise AllocatorError(f"invalid result/evidence ref: {ref!r}")
    return {
        "schema": ASSIGNMENT_SCHEMA,
        "assignment_id": _new_id("was"),
        "run_id": run_id,
        "task_id": _new_id("task"),
        "attempt_id": _new_id("att"),
        "tier": 1,
        "envelope_id": envelope_id or _new_id("wre"),
        "context_scope": {
            "full_checklist": full_checklist,
            "objective": objective,
            "specs_ref": specs_ref,
            "constraints_ref": constraints_ref,
            "tier2_result_refs": list(t2_result_refs),
            "evidence_refs": list(evidence_refs),
        },
        "completion_condition": completion_condition,
    }


# ---------------------------------------------------------------------------
# Assign op: tiered allocation (allocator proposes, governor disposes)
# ---------------------------------------------------------------------------

def _govern_or_refuse(govern_fn, proposal: dict, refusals_out: list | None) -> dict | None:
    """Consult govern_fn. Returns the governor verdict dict on allow, or None
    (recording a Refusal) on deny/exception. Fail-closed: a raising or
    unreachable governor denies the allocation (UNAVAILABLE)."""
    try:
        verdict = govern_fn(proposal)
    except Exception as exc:  # fail-closed on governor unavailability
        if refusals_out is not None:
            refusals_out.append({
                "refused": True,
                "task_id": proposal.get("task_id", ""),
                "unit_ref": proposal.get("unit_ref", ""),
                "reason_code": "UNAVAILABLE",
                "detail": f"govern_fn raised {type(exc).__name__}: {exc}",
            })
        return None
    if not isinstance(verdict, dict) or not verdict.get("allowed"):
        code = verdict.get("reason_code", "UNMAPPED_REASON") if isinstance(verdict, dict) else "UNMAPPED_REASON"
        if code not in REASON_CODES:
            code = "UNMAPPED_REASON"
        if refusals_out is not None:
            refusals_out.append({
                "refused": True,
                "task_id": proposal.get("task_id", ""),
                "unit_ref": proposal.get("unit_ref", ""),
                "reason_code": code,
                "detail": "governor denied allocation",
            })
        return None
    receipt_ref = verdict.get("governor_receipt_ref", "")
    if not receipt_ref:
        # An "allow" without a receipt is not an allocation (acceptance: every
        # allocation cites a governor receipt).
        if refusals_out is not None:
            refusals_out.append({
                "refused": True,
                "task_id": proposal.get("task_id", ""),
                "unit_ref": proposal.get("unit_ref", ""),
                "reason_code": "UNMAPPED_REASON",
                "detail": "governor allowed but cited no receipt",
            })
        return None
    return verdict


def assign_tiered(t3_units: list, t2_bundles: list, t1_kit: dict | None,
                  quota_snapshot: dict, *, govern_fn,
                  provider_plan: dict | None = None,
                  coordinator: QuotaCoordinator | None = None,
                  now_fn=None, refusals_out: list | None = None) -> list:
    """Assign op: T3 single checks -> T3 workers; T2 groups -> T2 workers;
    T1 complete kit -> T1 worker.

    Each assignment envelope's tier is validated (tier outside {1,2,3} is
    rejected -- no fourth tier). Every allocation consults govern_fn first;
    denied or unreservable proposals become Refusals (appended to refusals_out
    when provided), never silent drops.

    Idempotency (RT5-R1): the reserve request carries a deterministic
    idempotency key (pool_id + task_id + tier + units). Duplicate delivery of
    the same envelope resolves to the EXISTING reservation -- single spend,
    no new quota consumed. Distinct task_ids key differently, so the
    double-spend refusal for distinct tasks is unaffected.

    Returns list[Allocation]: {task_id, tier, unit_ref, provider, model,
    reservation_id, quota_snapshot, governor_receipt_ref, decided_at} plus an
    additive "assignment" field carrying the envelope (needed by schedule_order;
    additive fields are permitted within schema v1, sec 0.1).
    """
    if govern_fn is None:
        raise AllocatorError("govern_fn is required (fail-closed without a governor)")
    coord = coordinator if coordinator is not None else _default()
    plan = provider_plan if provider_plan is not None else coord.default_provider_plan
    now = _utc_now(now_fn)
    allocations: list[dict] = []

    ordered: list[tuple[int, dict]] = (
        [(3, u) for u in (t3_units or [])]
        + [(2, b) for b in (t2_bundles or [])]
        + ([(1, t1_kit)] if t1_kit is not None else [])
    )
    for expected_tier, envelope in ordered:
        tier = _check_tier(envelope.get("tier"))
        if tier != expected_tier:
            raise AllocatorError(
                f"envelope {envelope.get('assignment_id', '?')} declares tier={tier} "
                f"but was passed as tier {expected_tier}"
            )
        assignment_id = envelope.get("assignment_id", "")
        if not assignment_id:
            raise AllocatorError("assignment envelope missing assignment_id")
        task_id = _stable_task_id(assignment_id)  # stable across attempts (sec 0.3)
        attempt_id = _new_id("att")  # unique per attempt (sec 0.3)
        lane = plan.get(tier)
        if lane is None:
            raise AllocatorError(f"no provider plan for tier={tier}")
        proposal = {
            "task_id": task_id,
            "tier": tier,
            "unit_ref": assignment_id,
            "provider": lane["provider"],
            "model": lane["model"],
            "pool_id": lane["pool_id"],
            "units": 1,
        }
        verdict = _govern_or_refuse(govern_fn, proposal, refusals_out)
        if verdict is None:
            continue
        reserved = coord.reserve(
            lane["pool_id"],
            {"task_id": task_id, "attempt_id": attempt_id,
             "units": 1, "minter": "pipeline-allocator",
             "idempotency_key": _idempotency_key(lane["pool_id"], task_id, tier, 1)},
        )
        if reserved.get("refused"):
            if refusals_out is not None:
                refusals_out.append({
                    "refused": True,
                    "task_id": task_id,
                    "unit_ref": assignment_id,
                    "reason_code": reserved.get("reason_code", "UNMAPPED_REASON"),
                    "detail": reserved.get("detail", ""),
                })
            continue
        allocations.append({
            "task_id": task_id,
            "tier": tier,
            "unit_ref": assignment_id,
            "provider": lane["provider"],
            "model": lane["model"],
            "reservation_id": reserved["reservation_id"],
            "quota_snapshot": dict(quota_snapshot.get(lane["pool_id"], {})),
            "governor_receipt_ref": verdict["governor_receipt_ref"],
            "decided_at": _iso(now),
            "assignment": envelope,  # additive operational field (sec 0.1)
        })
    return allocations


# ---------------------------------------------------------------------------
# Schedule op: structural T3 -> T2 -> T1 ordering
# ---------------------------------------------------------------------------

def _ref_is_terminal(ref: str, terminal_results: dict) -> bool:
    """A result ref is terminal iff a check-result record exists for it
    (pass OR fail -- both are terminal for ordering; semantic pass-gating
    belongs to the PIPE-007 check ops, not the scheduler)."""
    return ref in terminal_results


def _sched_unit_ref(alloc: dict) -> str:
    """Terminal-ordering key for one allocation: unit_ref, else task_id.

    Mirrors driver._terminal_ref — the key settle() registers and
    schedule_order gates on. Kept in one place so the two cannot drift.
    """
    return str(alloc.get("unit_ref", "") or alloc.get("task_id", ""))


def schedule_order(allocations: list, terminal_results: dict) -> list:
    """Schedule op: return the schedulable subset of allocations in
    deterministic order.

    Structural ordering (not heuristic):
      - Tier 3 units: schedulable immediately (max parallelism).
      - Tier 2 bundles: schedulable when ALL of their t3_result_refs are
        terminal AND, for each bundle id in depends_on_bundles, that
        bundle's own t3_result_refs are terminal (inter-bundle ordering).
        A depends_on_bundles entry naming a bundle absent from this batch
        blocks scheduling (fail-closed: unverifiable dependency).
      - Tier 1 kit: schedulable when ALL t2_result_refs are terminal AND
        evidence_refs is non-empty. Degenerate kit with no T2 tier (every
        goal standalone): schedulable when ALL T3 unit refs are terminal
        (completed OR dead_letter — partial composition); with neither T2
        nor T3 refs, only bound evidence admits it.
    Within a tier, allocations sort by task_id for determinism.

    Canonical gate key: top-level "t3_result_refs", as emitted by
    partition.group_related. (An earlier revision read
    context_scope["tier3_result_refs"], which left the gate inert on raw
    partition envelopes -- key-name drift, fixed here.)
    """
    # Inter-bundle ordering index: bundle_id -> its t3_result_refs.
    # Keyed by bundle_id, falling back to assignment_id (the e2e adapter sets
    # assignment_id = bundle_id; raw partition envelopes carry bundle_id).
    bundle_refs: dict[str, list] = {}
    for alloc in allocations:
        if alloc.get("tier") != 2:
            continue
        env = alloc.get("assignment", {})
        if not isinstance(env, dict):
            continue
        key = env.get("bundle_id") or env.get("assignment_id")
        if key:
            bundle_refs[key] = list(env.get("t3_result_refs") or [])
    ready: list[dict] = []
    for alloc in allocations:
        tier = _check_tier(alloc.get("tier"))
        envelope = alloc.get("assignment", {})
        if not isinstance(envelope, dict):
            envelope = {}
        scope = envelope.get("context_scope", {}) if isinstance(envelope, dict) else {}
        if tier == 3:
            ready.append(alloc)
        elif tier == 2:
            refs = list(envelope.get("t3_result_refs") or [])
            blocked = False
            for dep_bid in envelope.get("depends_on_bundles") or []:
                dep_refs = bundle_refs.get(dep_bid)
                if dep_refs is None:
                    blocked = True  # fail-closed: dep bundle not in batch
                    break
                refs.extend(dep_refs)
            if not blocked and all(_ref_is_terminal(r, terminal_results)
                                   for r in refs):
                ready.append(alloc)
        elif tier == 1:
            # Canonical keys per sec 21: "tier2_result_refs", "evidence_refs".
            refs = scope.get("tier2_result_refs", [])
            evidence = scope.get("evidence_refs", [])
            if refs:
                if (all(_ref_is_terminal(r, terminal_results) for r in refs)
                        and evidence):
                    ready.append(alloc)
            else:
                # Degenerate kit: no T2 tier (every goal standalone), so
                # the kit integrates T3 units directly. HIGH 2026-10-10:
                # gating this kit on evidence_refs (appended only by T2
                # completion) left it structurally unschedulable — every
                # no-T2 run ended "blocked: upstream never terminal" with
                # surviving artifacts stranded. Schedulable once every T3
                # unit is terminal (completed OR dead_letter):
                # dead-lettered units contribute empty evidence and fail
                # their checklist items — partial composition, never a
                # blocked kit.
                t3_refs = [_sched_unit_ref(a) for a in allocations
                           if _check_tier(a.get("tier")) == 3]
                if t3_refs and all(_ref_is_terminal(r, terminal_results)
                                   for r in t3_refs):
                    ready.append(alloc)
                elif not t3_refs and evidence:
                    # No T3 tier either: only bound evidence admits the kit.
                    ready.append(alloc)
    # Deterministic order: structural T3 -> T2 -> T1, then task_id.
    order = {3: 0, 2: 1, 1: 2}
    ready.sort(key=lambda a: (order.get(a.get("tier"), 9), a.get("task_id", "")))
    return ready
