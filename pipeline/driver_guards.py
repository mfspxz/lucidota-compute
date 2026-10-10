"""PIPE driver guards — tier checks + fixed retry loop + quota guards.

Goals 4-5 of the driver work order. This module wires the EXISTING stack
(checks / retry / allocate / worker) into the driver's post-attempt and
pre-dispatch gates. It invents nothing: every decision is delegated to the
exact symbols of those modules. No provider calls, no timers, no heuristics.

  Tier checks (Goal 4):
    run_tier_check(tier, unit, artifact) -> checks.CheckResult
      tier 3 -> checks.check_t3_completion(unit, artifact)
      tier 2 -> checks.check_t2_consistency(bundle, artifacts)
      tier 1 -> checks.check_t1_coherence(kit, integrated_artifact)
    Tier gates (boundary rules, enforced here):
      T2 check runs only after all member T3 refs are terminal
        (t2_check_ready). T1 coherence only after all T2 refs are terminal
        (t1_check_ready). A ref is terminal iff a check-result record exists
        for it — pass or fail both terminate ordering (PIPE-004 rule).

  Retry loop (Goal 4):
    next_driver_action(failure_class, attempt, tier, max_attempts) wraps
      retry.next_action with the driver's --max-attempts bound: a
      retry_at_tail at or beyond max_attempts escalates to the class's
      exhausted action (queried from retry itself, never re-declared).
    RetryLoop.handle_failure applies the action:
      retry_at_tail -> requeue payload (tail) + deterministic backoff
      dead_letter   -> retry.write_dead_letter + sealed receipt
      blocked       -> stop dependents (their task_ids returned)
      failed        -> terminal failed
    classify_check maps a CheckResult to a retry failure class:
      pass -> None (no failure); fail -> VERIFICATION_FAILURE;
      unknown -> RETRYABLE (unmeasurable may clear; bounded attempts).

  Quota guards (Goal 5):
    QuotaGuard wraps allocate.QuotaCoordinator:
      - reserve_for_dispatch: band check, then reserve() with a deterministic
        idempotency key (at-least-once delivery = single spend).
      - RPM ceilings come from the seeded pools (NVIDIA 39 policy,
        Gemini 10 measured) — schedule sustainably below, enforced by the
        pool limit arithmetic in the coordinator.
      - TPM/concurrency: UNMEASURED -> refused NO_MEASURED_EVIDENCE, never
        invented. (The coordinator refuses kind != "rpm"; this module adds an
        explicit guard helper.)
      - NVIDIA band guard: pause dispatch at utilization >= 0.55 with a
        plain message. Utilization = (held + consumed) / limit.
      - Double-spend refused: distinct keys over the limit get
        BUDGET_EXCEEDED; a repeated key dedups to the existing reservation.
      - release / reconcile thin wrappers for post-dispatch accounting.
"""

from __future__ import annotations

import hashlib
import json
import math
from typing import Any, Dict, List, Optional, Sequence

try:  # pytest run from inside pipeline/ (bare-module convention)
    import allocate
    import checks
    import retry
    import worker
except ImportError:  # run from ~/workspace/compute (package convention)
    from pipeline import allocate
    from pipeline import checks
    from pipeline import retry
    from pipeline import worker

TIERS = (1, 2, 3)

#: Terminal states mirror retry.TERMINAL_STATES; AttemptRecord carries the
#: driver's final verdict per attempt.
ATTEMPT_TERMINAL = {
    "ok": "completed",
    "retry_at_tail": "running",
    "dead_letter": "dead_letter",
    "blocked": "blocked",
    "failed": "failed",
}

#: NVIDIA burn guard: pause dispatch when the band fills to this fraction.
NVIDIA_BAND_PAUSE = 0.55

BAND_PAUSE_MSG = "nvidia band guard: dispatch paused"


def _pool_numbers(pool: dict):
    """Extract (held, consumed, limit) or None when the pool's accounting
    is adversarial/degraded.

    C10-001: band_pause_report and utilization() divided straight through
    pool["held"]/["consumed"]/["limit"]. A crafted pool (limit=0 ->
    ZeroDivisionError; NaN held -> NaN utilization, which json.dumps emits
    as the invalid-JSON literal `NaN`; strings -> TypeError; negatives)
    leaked raw exceptions or poisoned downstream JSONL. Quota state this
    broken cannot support a dispatch decision, so degraded states are
    detected here and callers fail closed. Huge finite ints are fine
    (Python ints are unbounded; utilization just saturates).
    """
    try:
        held = pool["held"]
        consumed = pool["consumed"]
        limit = pool["limit"]
    except (KeyError, TypeError):
        return None
    for v in (held, consumed, limit):
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            return None
        if isinstance(v, float) and (math.isnan(v) or math.isinf(v)):
            return None
    if limit <= 0 or held < 0 or consumed < 0:
        return None
    return held, consumed, limit


def _json_safe_num(v):
    """A pool number safe for JSON serialization: ints pass through,
    finite floats pass through, anything else (NaN/inf/strings) -> None.
    NaN must never reach json.dumps (it emits the invalid literal NaN)."""
    if isinstance(v, bool):
        return None
    if isinstance(v, int):
        return v
    if isinstance(v, float) and math.isfinite(v):
        return v
    return None


def band_pause_report(coordinator: "allocate.QuotaCoordinator",
                      pool_id: str) -> Optional[Dict[str, Any]]:
    """NVIDIA burn guard: utilization >= 0.55 -> pause record with a plain
    message. Non-NVIDIA pools are never band-guarded. Utilization =
    (held + consumed) / limit.

    Fail-closed on degraded quota state (C10-001): a pool whose accounting
    is non-numeric, NaN/inf, negative, or has a non-positive limit pauses
    dispatch with utilization=None and an explicit reason instead of
    leaking ZeroDivisionError/TypeError or emitting NaN into JSON.
    """
    pool = coordinator.pools[pool_id]
    if not str(pool.get("profile_id", "")).startswith("nvidia"):
        return None
    nums = _pool_numbers(pool)
    if nums is None:
        return {
            "paused": True,
            "pool_id": pool_id,
            "profile_id": pool.get("profile_id"),
            "utilization": None,
            "threshold": NVIDIA_BAND_PAUSE,
            "held": _json_safe_num(pool.get("held")),
            "consumed": _json_safe_num(pool.get("consumed")),
            "limit": _json_safe_num(pool.get("limit")),
            "message": ("nvidia band guard: degraded quota state — "
                        "dispatch paused fail-closed"),
        }
    held, consumed, limit = nums
    util = (held + consumed) / limit
    if util < NVIDIA_BAND_PAUSE:
        return None
    return {
        "paused": True,
        "pool_id": pool_id,
        "profile_id": pool.get("profile_id"),
        "utilization": util,
        "threshold": NVIDIA_BAND_PAUSE,
        "held": pool["held"],
        "consumed": pool["consumed"],
        "limit": pool["limit"],
        "message": BAND_PAUSE_MSG,
    }


# ---------------------------------------------------------------------------
# Canonical JSON / hashing (same convention as checks.canonical_bytes)
# ---------------------------------------------------------------------------

def _canonical(obj: Any) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=True).encode("utf-8")


def _sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


# ---------------------------------------------------------------------------
# Tier check dispatch + tier gates
# ---------------------------------------------------------------------------

def run_tier_check(tier: int, unit: Dict[str, Any], artifact: Any) -> "checks.CheckResult":
    """Run the tier check for one unit attempt.

    tier 3: unit = T3 unit dict, artifact = artifact dict.
    tier 2: unit = T2 bundle dict, artifact = list of member artifact dicts.
    tier 1: unit = T1 kit dict, artifact = integrated artifact dict.
    Returns the CheckResult from the checks module (pass/fail/unknown).
    """
    if tier not in TIERS:
        raise ValueError(f"tier: {tier!r} not in {TIERS} (no fourth tier)")
    if tier == 3:
        return checks.check_t3_completion(unit, artifact)
    if tier == 2:
        return checks.check_t2_consistency(unit, artifact)
    return checks.check_t1_coherence(unit, artifact)


def check_ref_terminal(ref: str, terminal_results: Dict[str, Any]) -> bool:
    """A check-result ref is terminal iff a check-result record exists for it
    (pass OR fail — both are terminal for ordering; semantic pass-gating is
    the check ops' job, not the scheduler's)."""
    return ref in terminal_results


def _member_refs(obj: Dict[str, Any], *keys: str) -> List[str]:
    for key in keys:
        refs = obj.get(key)
        if refs:
            return list(refs)
    return []


def t2_check_ready(bundle: Dict[str, Any],
                   terminal_results: Dict[str, Any]) -> bool:
    """T2 consistency check may run only after ALL member T3 refs are
    terminal. Empty member refs -> not ready (fail-closed: nothing verified)."""
    refs = _member_refs(bundle, "t3_result_refs", "tier3_result_refs")
    return bool(refs) and all(check_ref_terminal(r, terminal_results) for r in refs)


def t1_check_ready(kit: Dict[str, Any],
                   terminal_results: Dict[str, Any],
                   allocations: Sequence[Dict[str, Any]] = ()) -> bool:
    """T1 coherence check may run only after ALL T2 refs are terminal.

    Refs are gathered from kit["t2_result_refs"], the T1 scope's
    "tier2_result_refs", and the check_ids of kit["tier2_refs"]. Degenerate
    kit with no T2 tier: ready once every T3 unit ref (from allocations)
    is terminal — completed OR dead_letter (partial composition; mirrors
    allocate.schedule_order, HIGH 2026-10-10). With neither T2 nor T3
    refs, bound evidence alone admits the kit. Otherwise fail-closed.
    """
    scope = kit.get("context_scope", {})
    if not isinstance(scope, dict):
        scope = {}
    refs: List[str] = _member_refs(kit, "t2_result_refs")
    refs += _member_refs(scope, "tier2_result_refs")
    t2_refs = kit.get("tier2_refs", [])
    if isinstance(t2_refs, list):
        refs += [r.get("check_id") for r in t2_refs
                 if isinstance(r, dict) and r.get("check_id")]
    refs = [r for r in refs if r]
    if refs:
        return all(check_ref_terminal(r, terminal_results) for r in refs)
    t3_refs = [str(a.get("unit_ref", "") or a.get("task_id", ""))
               for a in (allocations or []) if a.get("tier") == 3]
    t3_refs = [r for r in t3_refs if r]
    if t3_refs:
        return all(check_ref_terminal(r, terminal_results) for r in t3_refs)
    evidence = scope.get("evidence_refs", []) or kit.get("evidence_refs", [])
    return bool(evidence)


# ---------------------------------------------------------------------------
# Fixed retry loop (driver-bound max attempts)
# ---------------------------------------------------------------------------
    if refs:
        return all(check_ref_terminal(r, terminal_results) for r in refs)
    evidence = scope.get("evidence_refs", []) or kit.get("evidence_refs", [])
    return bool(evidence)


# ---------------------------------------------------------------------------
# Failure classification (CheckResult -> retry failure class)
# ---------------------------------------------------------------------------

def classify_check(result: "checks.CheckResult") -> Optional[str]:
    """Map a CheckResult outcome onto the retry failure vocabulary.

    pass -> None (no failure to retry); fail -> VERIFICATION_FAILURE (repair
    is a new attempt, per retry.py); unknown -> RETRYABLE (unmeasurable may
    clear on a fresh attempt; bounded by max attempts, then dead-letter).
    """
    if result.passed is True:
        return None
    if result.passed is False:
        return "VERIFICATION_FAILURE"
    return "RETRYABLE"


# ---------------------------------------------------------------------------
# Fixed retry loop (driver-bound max attempts)
# ---------------------------------------------------------------------------

def next_driver_action(failure_class: str, attempt: int, tier: int,
                       max_attempts: int) -> str:
    """retry.next_action bounded by the driver's --max-attempts.

    While attempt < max_attempts the class policy applies unchanged. A
    retry_at_tail decided at or beyond max_attempts escalates to the class's
    exhausted action — queried from retry itself via
    retry.next_action(failure_class, retry.MAX_ATTEMPTS, tier), so the
    per-class terminal mapping (RETRYABLE -> dead_letter, etc.) is never
    re-declared here.
    """
    if not isinstance(max_attempts, int) or max_attempts < 1:
        raise ValueError(f"max_attempts: positive int required, got {max_attempts!r}")
    action = retry.next_action(failure_class, attempt, tier)
    if action == "retry_at_tail" and attempt >= max_attempts:
        action = retry.next_action(failure_class, retry.MAX_ATTEMPTS, tier)
        if action == "retry_at_tail":  # pragma: no cover — defensive
            raise AssertionError("retry policy exhausted action not terminal")
    return action


def dead_letter_receipt(record: Dict[str, Any]) -> Dict[str, Any]:
    """Sealed receipt bound to a dead-letter record: sha256 over the canonical
    record bytes, deterministic receipt id derived from task_id + attempt."""
    digest = _sha256_hex(_canonical(record))
    return {
        "receipt_id": f"dlr-{record.get('task_id')}-a{record.get('attempts')}",
        "task_id": record.get("task_id"),
        "tier": record.get("tier"),
        "terminal_state": "dead_letter",
        "dead_letter_sha256": digest,
        "worker_taxonomy": record.get("worker_taxonomy"),
        "ts": record.get("ts"),
    }


def apply_terminal_state(record: "worker.AttemptRecord", action: str) -> "worker.AttemptRecord":
    """Stamp the driver's terminal verdict onto an AttemptRecord."""
    if action not in ATTEMPT_TERMINAL:
        raise ValueError(f"action {action!r} not a driver outcome")
    record.terminal_state = ATTEMPT_TERMINAL[action]
    return record


class RetryLoop:
    """Fixed retry loop for the driver: pure policy, injectable dead-letter
    path. The queue itself lives in the driver; this class decides and
    records, returning plain outcome dicts."""

    def __init__(self, max_attempts: int = 5, dead_letter_path=None) -> None:
        if not isinstance(max_attempts, int) or max_attempts < 1:
            raise ValueError("max_attempts: positive int required")
        self.max_attempts = max_attempts
        self._dead_letter_path = dead_letter_path or retry.DEAD_LETTER_PATH

    # -- failure handling ------------------------------------------------
    def handle_failure(self, task_id: str, tier: int, failure_class: str,
                       attempt: int, dependents: List[str] = (),
                       reason: str = "") -> Dict[str, Any]:
        """Apply the fixed retry rules to one failed attempt.

        Returns one of:
          {"action": "retry_at_tail", "requeue": {...}, "backoff_s": int}
          {"action": "dead_letter", "record": {...}, "receipt": {...}}
          {"action": "blocked", "blocked_dependents": [...]}
          {"action": "failed"}
        """
        action = next_driver_action(failure_class, attempt, tier,
                                    self.max_attempts)
        if action == "retry_at_tail":
            return {
                "action": "retry_at_tail",
                "requeue": {"task_id": task_id, "tier": tier,
                            "attempt": attempt + 1,
                            "failure_class": failure_class},
                "backoff_s": retry.backoff_for(failure_class, attempt, tier),
            }
        if action == "dead_letter":
            record = retry.write_dead_letter(
                task_id, tier, failure_class, attempt,
                reason or f"exhausted max_attempts={self.max_attempts}",
                path=self._dead_letter_path)
            return {"action": "dead_letter", "record": record,
                    "receipt": dead_letter_receipt(record)}
        if action == "blocked":
            return {"action": "blocked",
                    "blocked_dependents": list(dependents)}
        return {"action": "failed"}

    # -- check-result handling -------------------------------------------
    def handle_check(self, task_id: str, tier: int, attempt: int,
                     result: "checks.CheckResult",
                     dependents: List[str] = ()) -> Dict[str, Any]:
        """Apply the retry loop to one check result. Pass -> {"action": "ok"};
        fail/unknown -> classified and handled as a failure.

        Adoption sprint 2026-10-10 (check severities): a failed check with
        severity "warn" returns {"action": "warn"} -- the driver seals the
        verdict, records it in the falsification log, and continues WITHOUT
        dead-lettering. Only severity "fail" (the default) dead-letters.
        """
        failure_class = classify_check(result)
        if failure_class is None:
            return {"action": "ok", "check": result.to_dict()}
        if result.gate_action() == "warn":
            return {"action": "warn", "check": result.to_dict()}
        outcome = self.handle_failure(
            task_id, tier, failure_class, attempt, dependents,
            reason=f"check {result.op} outcome={result.passed}")
        # The verdict is evidence even when the action isn't "ok": a
        # check that ran and failed must leave its honest verdict sealed
        # in the run receipt (HIGH 2026-10-10 — a failed T1 gate must
        # name its missing pieces, not evaporate into "blocked").
        outcome["check"] = result.to_dict()
        return outcome


# ---------------------------------------------------------------------------
# Quota guards (pre-dispatch)
# ---------------------------------------------------------------------------

def _dispatch_idem_key(pool_id: str, task_id: str, attempt_id: str,
                       units: int) -> str:
    """Deterministic idempotency key for one dispatch: at-least-once delivery
    of the same (pool, task, attempt, units) resolves to one reservation."""
    raw = f"drv|{pool_id}|{task_id}|{attempt_id}|{units}"
    return "idem-" + hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]


class GuardTrip(Exception):
    """Raised when a guard trip stops dispatch. Carries a plain report."""

    def __init__(self, report: Dict[str, Any]) -> None:
        super().__init__(report.get("message", "guard trip"))
        self.report = dict(report)


class QuotaGuard:
    """Quota gates on every dispatch, wrapping allocate.QuotaCoordinator.

    reserve_for_dispatch resolves the pool from the tier provider plan, runs
    the NVIDIA band guard (pause at utilization >= 0.55), then reserves with
    an idempotency key. Refusals propagate as refusal dicts (the coordinator
    marks them {"refused": True, "reason_code": ...}).
    """

    def __init__(self, coordinator: Optional["allocate.QuotaCoordinator"] = None,
                 log_path=None, provider_plan=None) -> None:
        self.coordinator = (coordinator if coordinator is not None
                            else allocate.QuotaCoordinator(log_path=log_path))
        # Optional per-run provider plan override (--provider): maps tier ->
        # {"provider": canonical, "pool_id": ...}. Without it the
        # coordinator's default plan applies.
        self._plan_override = provider_plan

    # -- pool resolution -------------------------------------------------
    def pool_for(self, tier: int, provider: Optional[str] = None) -> str:
        """Resolve the pool_id for a tier from the provider plan.

        provider is normalized through allocate.canonical_provider, so
        adapter ids ("gemini-direct") and CLI ids ("deepseek") meet the
        plan's canonical ids ("gemini"/"deepseek"). A provider that does
        not match the tier's planned lane fails closed (red-team 8E:
        silently spending another provider's pool is misaccounting).
        """
        plan = (self._plan_override
                if self._plan_override is not None
                else self.coordinator.default_provider_plan)
        lane = plan.get(tier)
        if lane is None:
            raise allocate.AllocatorError(f"no provider plan for tier={tier}")
        if provider is not None:
            canon = allocate.canonical_provider(provider)
            if lane.get("provider") != canon:
                raise allocate.AllocatorError(
                    f"tier {tier} planned for {lane.get('provider')}, "
                    f"not {canon} (pool/provider mismatch refused)")
        pool_id = lane.get("pool_id")
        if not pool_id:
            raise allocate.AllocatorError(f"no pool_id for tier={tier}")
        return pool_id

    def utilization(self, pool_id: str) -> float:
        """Fraction of the pool consumed-or-held: (held + consumed) / limit.

        C10-001: raises allocate.AllocatorError (plain) on degraded quota
        state instead of leaking ZeroDivisionError/TypeError or returning
        NaN. No callers in-tree; the contract is fail-closed regardless.
        """
        pool = self.coordinator.pools[pool_id]
        nums = _pool_numbers(pool)
        if nums is None:
            raise allocate.AllocatorError(
                f"degraded quota state for pool_id={pool_id!r}: refusing "
                f"to compute utilization (fail-closed)")
        held, consumed, limit = nums
        return (held + consumed) / limit

    # -- NVIDIA band guard -----------------------------------------------
    def band_pause_report(self, pool_id: str) -> Optional[Dict[str, Any]]:
        """Delegate to the module-level NVIDIA band guard."""
        return band_pause_report(self.coordinator, pool_id)

    # -- dispatch reserve ------------------------------------------------
    def reserve_for_dispatch(self, task_id: str, tier: int,
                             attempt_id: str, units: int = 1,
                             provider: Optional[str] = None,
                             kind: str = "rpm") -> Dict[str, Any]:
        """Guard-then-reserve before one dispatch. Returns
        {"reservation": r} | {"refusal": r} | {"paused": pause_report}.
        kind != "rpm" (tpm/concurrency) is refused NO_MEASURED_EVIDENCE —
        the coordinator enforces this; it is surfaced here unchanged."""
        pool_id = self.pool_for(tier, provider)
        if kind == "rpm":
            pause = self.band_pause_report(pool_id)
            if pause is not None:
                return {"paused": pause}
        req = {
            "task_id": task_id,
            "attempt_id": attempt_id,
            "units": units,
            "minter": "pipeline-driver",
            "idempotency_key": _dispatch_idem_key(pool_id, task_id,
                                                 attempt_id, units),
        }
        result = self.coordinator.reserve(pool_id, req, kind=kind)
        if result.get("refused"):
            return {"refusal": result}
        return {"reservation": result}

    # -- post-dispatch accounting ----------------------------------------
    def release(self, reservation_id: str) -> bool:
        """reserved -> released."""
        return self.coordinator.release(reservation_id)

    def reconcile(self, reservation_id: str, actual_units: int) -> Optional[dict]:
        """reserved -> consumed with measured actuals."""
        return self.coordinator.reconcile(reservation_id, actual_units)

    # -- explicit unmeasured refusal --------------------------------------
    def refuse_unmeasured(self, pool_id: str, req: Dict[str, Any],
                          dim: str) -> Dict[str, Any]:
        """Refuse a dispatch that needs an unmeasured dimension (tpm /
        concurrency): NO_MEASURED_EVIDENCE, never invented capacity."""
        return self.coordinator.reserve(pool_id, dict(req), kind=dim)


# ---------------------------------------------------------------------------
# AttemptRecord helpers
# ---------------------------------------------------------------------------

def new_attempt_record(task_id: str, tier: int, attempt: int,
                       allocation_ref: str, artifact_ref: str) -> "worker.AttemptRecord":
    """Fresh AttemptRecord for one attempt; terminal_state starts running
    and is stamped by apply_terminal_state."""
    return worker.AttemptRecord(
        task_id=task_id,
        tier=tier,
        attempt=attempt,
        allocation_ref=allocation_ref,
        artifact_ref=artifact_ref,
        check_result_ref=None,
        terminal_state="running",
    )
