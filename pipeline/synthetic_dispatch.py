"""PIPE-010 synthetic dispatch harness: deterministic completion for trials.

Trial 4 proved the comparator fix (0 phantom dispatches, 0 crashes,
receipts verify) but measured NOTHING: adapter-bucket rate limiting
meant 0 provider completions across all windows, so coverage was
vacuous. The trial can only measure allocator/comparator wiring when
dispatches actually complete. This harness closes that methodology
gap: a fake provider adapter that deterministically COMPLETES
dispatches -- records actuals with provider/ts metadata, consumes
virtual quota, never touches real providers.

The fake provider id is "synthetic-dispatch": it can never collide
with a real provider, and any receipt carrying it is trivially
recognizable as trial evidence, never production data.

NEVER the default path: burn.py routes pacer dispatches through here
only under PIPELINE_SYNTHETIC_DISPATCH=1. Determinism: every output
is a pure function of (seed, inputs) -- the same seed replays
byte-identical actuals. 0 provider calls by construction: this module
imports no network code at all (asserted by test).
"""

from __future__ import annotations

import hashlib
import json
import os
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

try:
    from pipeline import shadow as _shadow
except ImportError:  # pytest in pipeline/: top-level module layout
    import shadow as _shadow

CDIR = Path(__file__).resolve().parent.parent
USAGE_LOG = CDIR / "synthetic-usage.jsonl"

PROVIDER_ID = "synthetic-dispatch"
PROVIDER_ALT = "synthetic-alt"  # injection only: forced PROVIDER_DIFF
MODEL = "synthetic-1"

# Completion timestamps are base_ts + seq * TS_STEP_S: the ORDER of
# completions (not wall clock) decides ORDER_DIFF, so a seeded shuffle
# of the completion order is a deterministic divergence injector.
TS_STEP_S = 60


class SyntheticError(Exception):
    """Fail-closed harness error. Never a raw TypeError/KeyError."""


class SyntheticQuotaExceeded(SyntheticError):
    """Raised when the virtual quota pool is spent."""


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _ts_add(base_ts: str, seconds: int) -> str:
    """Deterministic timestamp arithmetic on ISO Zulu strings."""
    try:
        base = datetime.strptime(base_ts, "%Y-%m-%dT%H:%M:%SZ")
    except (TypeError, ValueError) as exc:
        raise SyntheticError(f"bad base_ts {base_ts!r}: {exc}") from exc
    return (base.replace(tzinfo=timezone.utc)
            + timedelta(seconds=seconds)).strftime("%Y-%m-%dT%H:%M:%SZ")


def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


class VirtualQuota:
    """Deterministic virtual quota pool. No buckets, no network, no
    wall clock: acquire() is a pure counter. The trial spends virtual
    budget the way the engine spends real budget, so quota accounting
    (consumed / remaining / exhausted) is exercised end to end."""

    def __init__(self, limit: int = 10000, log_path: Path | None = None):
        if not isinstance(limit, int) or limit < 0:
            raise SyntheticError(f"bad quota limit {limit!r}")
        self.limit = limit
        self.consumed = 0
        self._log_path = Path(log_path) if log_path else None

    @property
    def remaining(self) -> int:
        return max(0, self.limit - self.consumed)

    def acquire(self, task_id: str = "") -> bool:
        """True and consume one unit, or False when spent. Never raises."""
        if self.consumed >= self.limit:
            return False
        self.consumed += 1
        self._log(task_id)
        return True

    def consume(self, task_id: str = "") -> None:
        """Consume one unit; raise SyntheticQuotaExceeded when spent."""
        if not self.acquire(task_id):
            raise SyntheticQuotaExceeded(
                f"virtual quota exhausted at {self.consumed}/{self.limit}")

    def snapshot(self) -> dict:
        return {"limit": self.limit, "consumed": self.consumed,
                "remaining": self.remaining}

    def _log(self, task_id: str) -> None:
        if self._log_path is None:
            return
        line = {"ts": _now_iso(), "kind": "quota",
                "provider": PROVIDER_ID, "task_id": task_id,
                "consumed": self.consumed, "remaining": self.remaining}
        self._log_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self._log_path, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(line, sort_keys=True) + "\n")


class SyntheticDispatchAdapter:
    """Fake provider adapter: deterministic completion, 0 real calls.

    Implements the driver adapter contract (execute(envelope) ->
    {"artifact_text", "response", "elapsed_seconds"}) so it can also
    serve as a --adapter target, plus complete_spec() for the burn
    pacer path, which returns the dispatch-fold actual with full
    provider/ts/slot metadata for the comparator.
    """

    # Quota-plane identity (same convention as the live adapters): the
    # driver/burn passes this to the quota guard so the pool matches.
    provider_id = PROVIDER_ID

    def __init__(self, seed: int = 0, quota: VirtualQuota | None = None,
                 usage_log: Path | None = None, now_fn=None):
        self.seed = seed
        self.quota = quota if quota is not None else VirtualQuota()
        self._usage_log = Path(usage_log) if usage_log else USAGE_LOG
        self._now = now_fn or _now_iso
        self.calls = 0

    # -- driver adapter contract ------------------------------------
    def execute(self, envelope: dict) -> dict:
        if not isinstance(envelope, dict):
            raise SyntheticError(
                "malformed envelope: "
                f"{type(envelope).__name__}")
        unit = (envelope.get("unit_ref") or envelope.get("envelope_id")
                or "unit")
        digest = _sha(f"{self.seed}|{unit}")
        # Virtual spend: derived from the input, never random.
        prompt = envelope.get("prompt_text") or ""
        prompt_tokens = max(1, len(prompt) // 4)
        output_tokens = 64 + (int(digest[:8], 16) % 128)
        self.quota.consume(str(unit))  # fail-closed on exhaustion
        self.calls += 1
        elapsed = round(0.001 + (int(digest[8:16], 16) % 50) / 1000, 3)
        self._log_usage(envelope, unit, prompt_tokens, output_tokens,
                        elapsed)
        return {
            "artifact_text": ("synthetic artifact\n"
                              f"unit={unit}\nseed={self.seed}\n"
                              f"digest={digest[:16]}\n"),
            "response": {
                "summary": f"{PROVIDER_ID} {MODEL} synthetic completion",
                "model": MODEL,
                "provider": PROVIDER_ID,
                "usage": {"prompt_tokens": prompt_tokens,
                          "output_tokens": output_tokens,
                          "total_tokens": prompt_tokens + output_tokens},
                "execution_id": f"syn-{digest[:12]}",
            },
            "elapsed_seconds": elapsed,
        }

    # -- burn pacer path --------------------------------------------
    def complete_spec(self, spec: dict, task_id: str, lane: str) -> dict:
        """Complete one pacer spec: consume virtual quota and return the
        dispatch-fold actual (provider/ts/slot metadata). Raises
        SyntheticQuotaExceeded when the virtual budget is spent, never
        a partial actual."""
        if not isinstance(spec, dict):
            raise SyntheticError(
                f"malformed spec: {type(spec).__name__}")
        if not task_id:
            raise SyntheticError("complete_spec needs a task_id")
        self.quota.consume(str(task_id))  # fail-closed on exhaustion
        self.calls += 1
        ts = self._now()
        slot = _shadow.slot_id_for(
            str(lane), int(spec.get("round", 0) or 0), spec)
        actual = {"event": "dispatched", "task_id": str(task_id),
                  "source": PROVIDER_ID, "model": MODEL, "at": ts,
                  "slot_id": slot, "lane": str(lane)}
        self._log_usage({"envelope_id": task_id}, task_id, 0, 0, 0.0)
        return actual

    def _log_usage(self, envelope: dict, unit: str, prompt_tokens: int,
                   output_tokens: int, elapsed: float) -> None:
        line = {"ts": self._now(), "kind": "usage",
                "envelope_id": (envelope.get("envelope_id")
                                if isinstance(envelope, dict) else None),
                "unit": str(unit), "provider": PROVIDER_ID,
                "model": MODEL, "status": "success",
                "prompt_tokens": prompt_tokens,
                "output_tokens": output_tokens, "elapsed_s": elapsed,
                "quota_remaining": self.quota.remaining}
        self._usage_log.parent.mkdir(parents=True, exist_ok=True)
        with open(self._usage_log, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(line, sort_keys=True) + "\n")


def run_synthetic_trial(*, plan: dict, seed: int = 0,
                        quota_limit: int = 10000, inject: dict | None = None,
                        base_ts: str = "2026-10-09T16:00:00Z",
                        step_s: int = TS_STEP_S,
                        receipts_path, window_id: str = "",
                        now_fn=None) -> dict:
    """Run one deterministic synthetic trial against a plan.

    Dispatches the plan's backlog allocations in plan order (clean) or
    a seeded completion order (injected), seals comparator receipts,
    and reports coverage. Failure injection (all deterministic given
    seed):

        inject={"order": "reverse"}   forced ORDER_DIFF on every task
        inject={"order": "shuffle"}   seeded completion-order shuffle
        inject={"provider": "alt"}    every actual on "synthetic-alt"
        inject={"provider": 0.5}      seeded 50% provider override
        inject={"unplanned": N}      N extra actuals outside the plan
        inject={"drop": N}            N seeded allocations never dispatch

    Stream-slot allocations complete under their own slot id (the
    comparator multi-matches them: always MATCH). Quota exhaustion
    leaves allocations undispatched (PLAN_UNEXECUTED receipts) and is
    counted, never silent. Returns actuals, sealed receipts, coverage,
    and the quota snapshot. 0 provider calls.
    """
    if not isinstance(plan, dict):
        raise SyntheticError(
            f"plan must be a dict, got {type(plan).__name__}")
    inject = dict(inject or {})
    rng = random.Random(seed)
    quota = VirtualQuota(limit=quota_limit)
    allocs = [a for a in plan.get("allocations", [])
              if isinstance(a, dict)]
    backlog = [a for a in allocs if not a.get("stream_slot")]
    stream = [a for a in allocs if a.get("stream_slot")]

    order_mode = inject.get("order")
    order = list(range(len(backlog)))
    if order_mode == "reverse":
        order = order[::-1]
    elif order_mode == "shuffle":
        rng.shuffle(order)
    elif order_mode is not None:
        raise SyntheticError(f"unknown order injection {order_mode!r}")

    drop_n = int(inject.get("drop", 0) or 0)
    dropped = set(rng.sample(range(len(backlog)),
                             min(drop_n, len(backlog)))) if drop_n else set()

    prov = inject.get("provider")
    if prov not in (None, "alt") and not isinstance(prov, float):
        raise SyntheticError(f"unknown provider injection {prov!r}")
    unplanned_n = int(inject.get("unplanned", 0) or 0)

    actuals: list = []
    quota_hits = 0
    seq = 0

    def _spend(key: str) -> bool:
        nonlocal quota_hits
        if quota.acquire(key):
            return True
        quota_hits += 1
        return False

    for pos in order:
        if pos in dropped:
            continue
        a = backlog[pos]
        tid = str(a.get("queue_task_id") or a.get("task_id")
                  or f"syn-{pos}")
        if not _spend(tid):
            continue  # planned, never dispatched -> PLAN_UNEXECUTED
        p = PROVIDER_ID
        if prov == "alt" or (isinstance(prov, float)
                             and rng.random() < prov):
            p = PROVIDER_ALT
        actuals.append({"task_id": tid, "slot_id": "",
                        "provider": p, "model": MODEL,
                        "ts": _ts_add(base_ts, seq * step_s),
                        "status": "completed",
                        "evidence": "synthetic-trial"})
        seq += 1
    for a in stream:
        slot = str(a.get("stream_slot"))
        if not _spend(slot):
            continue
        actuals.append({"task_id": slot, "slot_id": slot,
                        "provider": PROVIDER_ID, "model": MODEL,
                        "ts": _ts_add(base_ts, seq * step_s),
                        "status": "completed",
                        "evidence": "synthetic-trial"})
        seq += 1
    for i in range(unplanned_n):
        actuals.append({"task_id": f"syn-unplanned-{i}", "slot_id": "",
                        "provider": PROVIDER_ID, "model": MODEL,
                        "ts": _ts_add(base_ts, seq * step_s),
                        "status": "completed",
                        "evidence": "synthetic-trial"})
        seq += 1

    receipts = _shadow.compare_shadow(
        plan=plan, actual_dispatches=actuals,
        window_id=window_id or str(plan.get("window_id", "")),
        cycle=plan.get("cycle"), now_fn=now_fn,
        receipts_path=Path(receipts_path))
    classified = [(r["payload"]["task_id"], r["payload"]["class"],
                   r["payload"]["planned"], r["payload"]["actual"])
                  for r in receipts]
    coverage = _shadow.coverage_report(plans=[plan],
                                       classified=classified)
    by_class: dict = {}
    for _t, cls, _p, _a in classified:
        by_class[cls] = by_class.get(cls, 0) + 1
    return {"actuals": actuals, "receipts": receipts,
            "by_class": by_class, "coverage": coverage,
            "quota": quota.snapshot(), "quota_exhausted": quota_hits}
