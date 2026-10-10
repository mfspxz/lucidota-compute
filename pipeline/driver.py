"""pipeline.driver — CLI driver for the batch-compile pipeline.

Work order (~/workspace/batch-compile/driver.work-order.txt):
  Goals 1+2: argparse CLI skeleton + dry-run planning path.
  Goal 6 (this lane): --shadow/--live execution, envelope-sealed
      run receipts, final reports.
  Goal 7 (this lane): full test suite (driver_test.py).
  Goal 8 (this lane): DRIVER.md documentation.

Modes:
  --dry-run : plan only. No dispatch, no provider calls, no quota spend.
              Writes a sealed run receipt + report (zero attempts).
  --shadow  : full dispatch loop through FakeAdapter (0 provider calls),
              records shadow-would-dispatch.jsonl, real quota accounting.
  --live    : full dispatch through an INJECTED provider adapter.
              adapter=None -> plain error, exit 1 (no silent dry-run).

Exit codes: 0 success, 1 run failed, 2 usage error.

Execution loop (shadow/live): for each scheduled allocation, in
schedule_order with terminal-result gating:
  quota guard reserve (idempotent) -> dispatch_plan (one allocation) ->
  tier check -> retry loop (bounded by --max-attempts, requeue at tail,
  dead-letter.jsonl, blocked dependents) -> release/reconcile.
Guard pause/refusal stops dispatch; completed work is kept.

Run receipt (<run-dir>/run-receipt.json) is envelope-sealed: a sha256
chain over the attempt receipts in dispatch order. verify_run_receipt()
recomputes the chain; any tamper is reported, never silently accepted.

0 provider calls in this module: only the injected adapter touches a
provider, and the shipped fake adapter touches nothing.
"""

from __future__ import annotations

import argparse
import hashlib
import hmac
import importlib
import json
import os
import re
import stat
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

try:
    import fcntl
except ImportError:  # non-POSIX: no flock; claim refuses (fail closed)
    fcntl = None


# ---------------------------------------------------------------------------
# Code-identity snapshot (MEDIUM wave18 2026-10-10, batch15-cycle43)
# ---------------------------------------------------------------------------
# The snapshot machinery lives in pipeline/code_snapshot.py (stdlib-only)
# and the snapshot itself is taken on the FIRST lines of
# pipeline/__init__.py: every ``from pipeline import X`` executes the
# package init before the submodule loads, so the snapshot precedes ALL
# measured imports regardless of entry point. The batch-13 placement
# (first lines of driver.py) closed the wave-16 swap-restore bypass only
# for driver-first entry points; a checks/worker-first import reopened
# it deterministically with a false-clean attestation.
#
# Importing the names from the package executes pipeline/__init__.py
# first (it is already fully initialized when driver loads as
# pipeline.driver), so by the time this line runs the snapshot is taken.
# Standalone path (pytest run from inside pipeline/, sys.path has "."
# so there is no pipeline package): take the fallback snapshot from
# the stdlib-only machinery module, before the measured imports below.
try:
    from pipeline import (
        _IMPORT_TIME_DIGESTS,
        _audit_live_modules,
        _code_ref_files,
        _diff_code_ref_digests,
        _digest_sha256,
        _module_state_digest,
        _snapshot_import_time_digests,
        _truncate_drift,
    )
except ImportError:
    from code_snapshot import (
        _audit_live_modules,
        _code_ref_files,
        _diff_code_ref_digests,
        _digest_sha256,
        _module_state_digest,
        _snapshot_import_time_digests,
        _truncate_drift,
    )
    _IMPORT_TIME_DIGESTS: dict = _snapshot_import_time_digests()


try:  # `python3 -m pipeline.driver` from ~/workspace/compute
    from pipeline import allocate, checks, partition, workorder
    from pipeline import artifact_cache, driver_dispatch, driver_guards
    from pipeline import falsification, flags, receipt_export
    from pipeline.checks import check_composition as _check_composition
except ImportError:  # pytest run from inside pipeline/ (sys.path has ".")
    import allocate
    import artifact_cache
    import checks
    from checks import check_composition as _check_composition
    import falsification
    import partition
    import receipt_export
    import workorder
    import driver_dispatch
    import driver_guards
    import flags

EXIT_OK = 0
EXIT_RUN_FAILED = 1
EXIT_USAGE = 2

ASSIGNMENT_SCHEMA = "lucidota-sched/1#worker-assignment-envelope"
RUN_RECEIPT_SCHEMA = "lucidota-sched/1#run-receipt"

SPECS_REF_DRYRUN = "dry-run:none"
CONSTRAINTS_REF_DRYRUN = "dry-run:none"

_TIER_ORDER = {3: 0, 2: 1, 1: 2}


# ---------------------------------------------------------------------------
# argparse (Goal 1)
# ---------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="pipeline.driver",
        description=(
            "Execute a plain-text work-order file end-to-end through the "
            "batch-compile pipeline: parse -> partition -> assign -> schedule "
            "-> dispatch -> tier checks -> receipts."
        ),
    )
    p.add_argument("work_order", metavar="WORK_ORDER",
                   help="path to the plain-text work-order file")
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--dry-run", action="store_true",
                      help="plan only: print the run plan, dispatch nothing")
    mode.add_argument("--shadow", action="store_true",
                      help="full dispatch loop through the fake adapter "
                           "(0 provider calls) + would-dispatch log")
    mode.add_argument("--live", action="store_true",
                      help="full dispatch through an injected provider "
                           "adapter (adapter=None is a plain error)")
    p.add_argument("--provider", default=None,
                   help="override provider for every tier in the plan")
    p.add_argument("--adapter", default=None, metavar="MODULE:CLASS",
                   help="provider adapter for --live, as dotted.module:ClassName "
                        "(class must implement execute(envelope)->dict; "
                        "instantiated with no arguments)")
    p.add_argument("--run-dir", default=None,
                   help="run directory (default: ./runs/<run_id>)")
    p.add_argument("--force-run-dir", action="store_true", default=False,
                   help="allow overwriting a SEALED run-receipt.json in "
                        "--run-dir (rewrites a finished run's history; "
                        "default refuses)")
    p.add_argument("--materialize-dir", default=None, metavar="DIR",
                   help="copy completed T3 artifacts to DIR after a clean "
                        "run (overrides the work order's Materialize-Dir:)")
    p.add_argument("--timeout-secs", type=int, default=300,
                   help="per-unit timeout in seconds (default: 300)")
    p.add_argument("--max-attempts", type=int, default=3,
                   help="max attempts per unit before dead-letter (default: 3)")
    return p


def _fail_usage(msg: str) -> int:
    print(f"usage error: {msg}", file=sys.stderr)
    return EXIT_USAGE


def parse_args(argv=None) -> argparse.Namespace:
    parser = build_parser()
    args = parser.parse_args(argv)  # exits 2 on usage errors (incl. mode rules)
    if args.timeout_secs is not None and args.timeout_secs <= 0:
        parser.error("--timeout-secs must be > 0")  # exit 2
    if args.max_attempts is not None and args.max_attempts <= 0:
        parser.error("--max-attempts must be > 0")  # exit 2
    return args


def mode_of(args: argparse.Namespace) -> str:
    if args.dry_run:
        return "dry-run"
    if args.shadow:
        return "shadow"
    return "live"


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------

def _utc_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def make_run_id(wo_sha256: str) -> str:
    # Red-team 7B: second-granularity stamps collide when two runs of the
    # same work order start in the same second -> identical run dir ->
    # silent last-writer-wins clobber of run-receipt.json/report.json
    # (the foreign-receipt check passes: same work_order_sha256).
    # Microseconds + pid make every run in every process unique.
    # run_id identifies a RUN, not a work order: re-runs legitimately
    # differ, and no consumer depends on same-second determinism.
    now = datetime.now(timezone.utc)
    stamp = now.strftime("%Y%m%dT%H%M%SZ")
    return (f"run-{stamp}.{now.microsecond:06d}-"
            f"{os.getpid()}-{wo_sha256[:8]}")


def _canonical_bytes(obj) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=True).encode("utf-8")


def _sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _sched_key(alloc: dict):
    return (_TIER_ORDER.get(alloc.get("tier"), 9), alloc.get("task_id", ""))


class _GuardAbort(Exception):
    """Internal: a quota guard paused/refused dispatch. Carries the record."""

    def __init__(self, record: dict) -> None:
        super().__init__(str(record.get("message")
                             or record.get("reason_code")
                             or "guard trip"))
        self.record = dict(record)


# ---------------------------------------------------------------------------
# Plan pipeline (Goals 2 + 6)
# ---------------------------------------------------------------------------

def _assignment_envelope(assignment_id: str, tier: int, context_scope: dict,
                         completion, run_id: str, extra: dict | None = None) -> dict:
    """Promote a raw partition envelope to a worker-assignment envelope.

    Mirrors the promotion the e2e lane does: assignment_id pinned to the
    stable unit/bundle id so task_ids are deterministic per work order.
    """
    env = {
        "schema": ASSIGNMENT_SCHEMA,
        "assignment_id": assignment_id,
        "run_id": run_id,
        "task_id": "task-" + assignment_id,
        "attempt_id": "att-" + assignment_id,
        "tier": tier,
        "envelope_id": "wre-" + assignment_id,
        "context_scope": context_scope,
        "completion_condition": completion,
    }
    if extra:
        env.update(extra)
    return env


def _t3_envelope(unit: dict, run_id: str) -> dict:
    return _assignment_envelope(
        unit["unit_id"], 3,
        {
            "goal_n": unit.get("goal_n"),
            "goal_ref": unit.get("goal_ref"),
            "inputs": unit.get("inputs", {}),
            "prompt_ref": unit.get("prompt_ref"),
        },
        unit.get("completion"),
        run_id,
    )


def _t2_envelope(bundle: dict, run_id: str) -> dict:
    return _assignment_envelope(
        bundle["bundle_id"], 2,
        {
            "goal_ns": bundle.get("goal_ns", []),
            "shared_context_refs": bundle.get("shared_context_refs", []),
        },
        bundle.get("completion"),
        run_id,
        # Canonical top-level keys: schedule_order reads t3_result_refs and
        # depends_on_bundles off the envelope directly, exactly as
        # partition.group_related emits them.
        extra={
            "bundle_id": bundle["bundle_id"],
            "t3_result_refs": list(bundle.get("t3_result_refs") or []),
            "depends_on_bundles": list(bundle.get("depends_on_bundles") or []),
        },
    )


def _dry_run_governor():
    """Governor for dry-run: always approves, cites a dry-run receipt."""
    def govern(proposal: dict) -> dict:
        return {
            "allowed": True,
            "governor_receipt_ref": "dry-run:approved:" + proposal.get("task_id", ""),
            "reason_code": None,
        }
    return govern


def _exec_governor():
    """Governor for shadow/live execution: always approves, cited per run."""
    def govern(proposal: dict) -> dict:
        return {
            "allowed": True,
            "governor_receipt_ref": "exec:approved:" + proposal.get("task_id", ""),
            "reason_code": None,
        }
    return govern


class DryRunQuotaCoordinator(allocate.QuotaCoordinator):
    """Quota coordinator for dry-run: reserve() never touches pool state.

    Returns deterministic synthetic reservation records and records the
    requests it saw. No quota is held, spent, logged, or mutated — a dry
    run cannot double-spend or starve a real run.
    """

    def __init__(self) -> None:
        super().__init__(pools={})
        self.dry_requests: list[dict] = []

    def reserve(self, pool_id: str, req: dict, kind: str = "rpm") -> dict:
        self.dry_requests.append({"pool_id": pool_id, "req": dict(req),
                                  "kind": kind})
        seq = len(self.dry_requests)
        return {
            "reservation_id": f"dry-rsv-{seq:04d}",
            "pool_id": pool_id,
            "task_id": req.get("task_id", ""),
            "attempt_id": req.get("attempt_id", ""),
            "units": req.get("units", 1),
            "state": "dry-run",
            "dry_run": True,
            "idempotency_key": req.get("idempotency_key", ""),
        }


def _promote_raw(t3_units: list, t2_bundles: list, t1_kit: dict) -> tuple:
    """Lane-B contract promotion: raw partition dict + additive
    assignment_id = unit_id / bundle_id. dispatch_plan's build_envelope
    consumes exactly this shape (worker.t3/t2/t1_envelope inputs)."""
    t3 = [dict(u, assignment_id=u["unit_id"]) for u in t3_units]
    t2 = [dict(b, assignment_id=b["bundle_id"]) for b in t2_bundles]
    kit = dict(t1_kit)
    return t3, t2, kit


def _plan_core(wo_text: str, wo_sha256: str, run_id: str,
               provider: str | None, coordinator,
               govern_fn, raw: bool) -> dict:
    """Shared plan pipeline. raw=False: dry-run wrapper envelopes
    (Goal 2). raw=True: lane-B raw+assignment_id promotion (Goal 6 exec)."""
    pw, errors = workorder.parse_workorder(wo_text, created_by="pipeline-driver")
    if pw is None:
        return {"ok": False, "errors": list(errors)}
    ok, verrs = workorder.validate_parsed(pw)
    if not ok:
        return {"ok": False, "errors": list(verrs)}
    pw_dict = pw.to_dict()
    # MEDIUM J-004: the driver never commits to unbounded dispatch.
    # (The format validator deliberately allows large goal counts --
    # partition/assign handle them; execution is what gets bounded.)
    n_goals = len(pw_dict.get("goals", []))
    if n_goals > workorder.MAX_GOALS:
        return {"ok": False, "errors": [
            f"workorder: {n_goals} goals exceeds MAX_GOALS="
            f"{workorder.MAX_GOALS} (split into smaller work orders)"]}
    # HIGH J-012: refuse hostile directives smuggled in goal text
    # before anything is partitioned or dispatched.
    intent_errors = _scan_hostile_intent(pw_dict)
    if intent_errors:
        return {"ok": False, "errors": intent_errors}
    # Adoption sprint 2026-10-10: mixed-script spans (homoglyph attack
    # shape, checks.mixed_script_spans) are a warn, not a refusal. Each
    # hit is recorded in the falsification log; the plan carries them
    # and proceeds.
    script_warnings = _scan_mixed_script_spans(pw_dict)
    for w in script_warnings:
        _record_plan_warning(run_id, w)

    t3_units = partition.partition_checklist(pw_dict)
    t2_bundles = partition.group_related(pw_dict, t3_units)

    t2_ref_ids = [b["bundle_id"] for b in t2_bundles]
    t1_kit = allocate.assemble_t1_kit(
        pw_dict, t2_ref_ids, [],
        specs_ref=SPECS_REF_DRYRUN,
        constraints_ref=CONSTRAINTS_REF_DRYRUN,
        run_id=run_id,
    )
    # The allocator mints a random assignment_id for the kit; pin it to a
    # deterministic value so task_ids (and idempotency keys derived from
    # them) are stable per work order across runs.
    t1_kit["assignment_id"] = (
        "was-" + hashlib.sha256(f"{wo_sha256}|t1-kit".encode()).hexdigest()[:12]
    )

    if raw:
        t3_envs, t2_envs, kit_env = _promote_raw(t3_units, t2_bundles, t1_kit)
    else:
        t3_envs = [_t3_envelope(u, run_id) for u in t3_units]
        t2_envs = [_t2_envelope(b, run_id) for b in t2_bundles]
        kit_env = t1_kit

    provider_plan = None
    if provider:
        provider_plan = {
            tier: {"provider": provider, "model": "dry-run",
                   "pool_id": f"dry-{provider}"}
            for tier in (1, 2, 3)
        }

    refusals: list = []
    allocations = allocate.assign_tiered(
        t3_envs, t2_envs, kit_env, coordinator.snapshot(),
        govern_fn=govern_fn,
        provider_plan=provider_plan,
        coordinator=coordinator,
        refusals_out=refusals,
    )
    # Structural schedule projection: what schedule_order admits with zero
    # terminal results (dispatchable at t=0).
    runnable_now = allocate.schedule_order(allocations, {})

    plan = {
        "ok": True,
        "run_id": run_id,
        "work_order_id": pw_dict.get("work_order_id", ""),
        "objective": pw_dict.get("objective", ""),
        # Adoption sprint 2026-10-10: mixed-script warn annotations
        # (non-blocking; see _scan_mixed_script_spans).
        "warnings": script_warnings,
        "work_order_sha256": wo_sha256,
        "n_goals": len(pw_dict.get("goals", [])),
        "t3_units": len(t3_units),
        "t2_bundles": len(t2_bundles),
        "t1_kit": 1,
        "allocations": allocations,
        "runnable_at_t0": runnable_now,
        "refusals": refusals,
        "max_provider_calls": pw_dict.get("max_provider_calls"),
        "materialize_dir": pw_dict.get("materialize_dir"),
        "provider_plan_used": (
            provider_plan if provider_plan is not None
            else coordinator.default_provider_plan
        ),
    }
    if raw:
        plan["raw_units"] = t3_units
        plan["raw_bundles"] = t2_bundles
        plan["kit_raw"] = t1_kit
    else:
        plan["dry_quota_requests"] = list(coordinator.dry_requests)
    return plan


def plan_dry_run(wo_text: str, wo_sha256: str, run_id: str,
                 provider: str | None = None) -> dict:
    """Run the full plan pipeline. Returns a plan dict (no dispatch)."""
    return _plan_core(wo_text, wo_sha256, run_id, provider,
                      DryRunQuotaCoordinator(), _dry_run_governor(),
                      raw=False)


def _deps_of(alloc: dict) -> str:
    env = alloc.get("assignment", {}) or {}
    tier = alloc.get("tier")
    if tier == 2:
        refs = env.get("t3_result_refs") or []
        deps = env.get("depends_on_bundles") or []
        return f"t3_refs={len(refs)} bundles={len(deps)}"
    if tier == 1:
        scope = env.get("context_scope", {}) or {}
        refs = scope.get("tier2_result_refs") or []
        return f"t2_refs={len(refs)} + evidence"
    return "none"


def format_plan(plan: dict) -> str:
    lines = []
    lines.append(f"run_id: {plan['run_id']}")
    lines.append(f"work_order_id: {plan['work_order_id']}")
    lines.append(f"work_order_sha256: {plan['work_order_sha256']}")
    lines.append(f"mode: dry-run (no dispatch, no provider calls, no quota)")
    lines.append(f"objective: {plan['objective']}")
    lines.append("")
    lines.append("plan summary:")
    lines.append(f"  goals: {plan['n_goals']}")
    lines.append(f"  tier 3 units: {plan['t3_units']}")
    lines.append(f"  tier 2 bundles: {plan['t2_bundles']}")
    lines.append(f"  tier 1 kit: {plan['t1_kit']}")
    if plan["refusals"]:
        lines.append(f"  refusals: {len(plan['refusals'])}")
    lines.append("")
    lines.append("scheduled order (structural T3 -> T2 -> T1, then task_id):")
    for a in sorted(plan["allocations"], key=_sched_key):
        lines.append(
            f"  [T{a['tier']}] {a['task_id']} "
            f"provider={a['provider']} model={a['model']} "
            f"deps: {_deps_of(a)}"
        )
    lines.append("")
    runnable_ids = {a["task_id"] for a in plan["runnable_at_t0"]}
    gated = [a["task_id"] for a in plan["allocations"]
             if a["task_id"] not in runnable_ids]
    lines.append(
        f"dispatchable at t=0 (schedule_order, 0 terminal results): "
        f"{len(runnable_ids)} of {len(plan['allocations'])}"
    )
    if gated:
        lines.append(f"gated on upstream completion: {', '.join(gated)}")
    lines.append("")
    lines.append("dry-run complete: nothing dispatched, nothing reserved.")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Run receipts + reports (Goal 6)
# ---------------------------------------------------------------------------

def _seal_key() -> bytes | None:
    """Operator-held seal key (HIGH J-009 2026-10-10).

    PIPELINE_SEAL_KEY, when set, upgrades the run-receipt seal from
    tamper-evident to authenticated: chain steps become HMAC-SHA256
    under the key instead of plain SHA256, so tampering + resealing
    with the public seal_run_receipt() no longer verifies clean --
    the attacker doesn't have the key. The key never enters the
    receipt; the receipt declares seal.keyed so verifiers know the
    seal's strength. Unset (default): legacy unkeyed chain, declared
    keyed=false (honest about the weaker guarantee).
    """
    raw = os.environ.get("PIPELINE_SEAL_KEY", "")
    return raw.encode("utf-8") if raw else None


def _chain_step(prev: str, receipt_id: str, receipt_digest: str,
                key: bytes | None) -> str:
    data = _canonical_bytes({"prev": prev, "receipt_id": receipt_id,
                             "receipt_digest": receipt_digest})
    if key is not None:
        return hmac.new(key, data, hashlib.sha256).hexdigest()
    return _sha256_hex(data)


def seal_run_receipt(attempts: list, key: bytes | None = None) -> dict:
    """Envelope seal: sha256 chain over attempt receipts in dispatch order.

    attempts: list of {"receipt_id", "receipt_digest"}. The chain head binds
    the full ordered sequence; any reorder/tamper changes the head.
    key (None = read PIPELINE_SEAL_KEY): when set, steps are HMAC-SHA256
    under the key (authenticated seal); otherwise plain SHA256
    (tamper-evident only). The receipt records which it is.
    """
    if key is None:
        # None means "not provided" -> read env. An explicit empty key
        # is treated as unkeyed (there is no key to authenticate with).
        key = _seal_key()
    if not key:
        key = None
    prev = "genesis"
    for a in attempts:
        prev = _chain_step(prev, a.get("receipt_id", ""),
                           a.get("receipt_digest", ""), key)
    return {"chain_head": prev, "n_attempts": len(attempts),
            "keyed": key is not None}


def verify_run_receipt(receipt: dict, key: bytes | None = None) -> list[str]:
    """Verify a run receipt by recomputation. Returns violations (empty =
    valid). Checks: every attempt's receipt_digest against its embedded
    attempt_receipt, and the seal chain head against the sealed sequence.

    key (None = read PIPELINE_SEAL_KEY): must be the key the receipt was
    sealed with. A receipt sealed keyed that is verified without the key
    fails with seal_key_missing (fail-closed) -- never a silent pass.
    Temporal binding (HIGH J-010): every attempt's recorded_at must parse
    as ISO-8601, fall inside the run's [started_at, finished_at] window,
    and be monotone non-decreasing in dispatch order.
    """
    if not isinstance(receipt, dict):
        return ["malformed_receipt"]
    violations: list[str] = []
    if receipt.get("schema") != RUN_RECEIPT_SCHEMA:
        violations.append("schema_mismatch")
    attempts = receipt.get("attempts")
    if not isinstance(attempts, list):
        return violations + ["attempts_not_a_list"]
    sealed_inputs: list[dict] = []
    for a in attempts:
        if not isinstance(a, dict):
            violations.append("attempt_entry_malformed")
            continue
        rec = a.get("attempt_receipt")
        if not isinstance(rec, dict):
            violations.append(
                f"missing_attempt_receipt:{a.get('task_id', '?')}")
            continue
        want = _sha256_hex(_canonical_bytes(rec))
        if a.get("receipt_digest") != want:
            violations.append(
                f"receipt_digest_mismatch:{a.get('task_id', '?')}")
        sealed_inputs.append({
            "receipt_id": a.get("receipt_id", ""),
            "receipt_digest": a.get("receipt_digest", ""),
        })
    if key is None:
        key = _seal_key()
    seal = receipt.get("seal") or {}
    if not isinstance(seal, dict):
        # A non-dict seal is malformed, not a chain to recompute --
        # never let .get raise a raw AttributeError (red-team 9A).
        return violations + ["seal_malformed"]
    if seal.get("keyed") and key is None:
        # Authenticated seal, no key offered: cannot verify. Fail
        # closed with a named violation, not a generic mismatch.
        violations.append("seal_key_missing")
    elif seal_run_receipt(sealed_inputs, key=key) != {
            "chain_head": seal.get("chain_head", ""),
            "n_attempts": seal.get("n_attempts", -1),
            "keyed": seal.get("keyed", False)}:
        violations.append("seal_chain_mismatch")
    violations.extend(_check_temporal_binding(receipt, attempts))
    return violations


def _parse_iso(ts: str | None) -> datetime | None:
    """Parse an ISO-8601 timestamp; None on any failure (never raises)."""
    if not isinstance(ts, str) or not ts:
        return None
    try:
        dt = datetime.fromisoformat(ts.replace("Z", "+00:00"))
    except (ValueError, OverflowError):
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt


def _check_temporal_binding(receipt: dict, attempts: list) -> list[str]:
    """HIGH J-010: bind attempt timestamps to the run window.

    Every attempt's recorded_at must parse as ISO-8601, fall inside the
    run's [started_at, finished_at] window, and be monotone
    non-decreasing in dispatch order. A resealed receipt with backdated
    attempts (2020 for a 2026 run) now fails loudly instead of
    verifying clean. Unparseable timestamps fail closed.
    """
    violations: list[str] = []
    start = _parse_iso(receipt.get("started_at"))
    end = _parse_iso(receipt.get("finished_at"))
    if start is None or end is None:
        # No window to bind against (hand-built receipt): the seal still
        # covers integrity; time claims are simply unchecked.
        return violations
    prev: datetime | None = None
    for a in attempts:
        if not isinstance(a, dict):
            continue
        rec = a.get("attempt_receipt")
        if not isinstance(rec, dict):
            continue
        task = str(a.get("task_id", "?"))
        ts = _parse_iso(rec.get("recorded_at"))
        if ts is None:
            violations.append(f"recorded_at_unparseable:{task}")
            continue
        if not (start <= ts <= end):
            violations.append(f"recorded_at_out_of_window:{task}")
        if prev is not None and ts < prev:
            violations.append(f"recorded_at_not_monotone:{task}")
        prev = ts if prev is None or ts > prev else prev
    return violations


def _build_run_receipt(*, run_id: str, work_order_id: str,
                       work_order_sha256: str, mode: str,
                       provider: str | None, plan: dict,
                       attempts: list, checks: list, dead_letters: list,
                       blocked: list, guard_trips: list, quota_used: dict,
                       tamper_events: list | None = None,
                       kill_events: list | None = None,
                       composition: dict | None = None,
                       composition_failed: bool = False,
                       # MEDIUM wave16 code_ref_drift (batch 13, cycle 38):
                       # the drift field was sealed as evidence with zero
                       # consumers -- no gate refused a drifted run, nothing
                       # surfaced it, exit stayed 0 (4th tripwire-without-
                       # consumer instance). Non-empty drift now fails the
                       # run, same treatment as the composition gate.
                       code_ref_drifted: bool = False,
                       provider_call_budget: int | None = None,
                       provider_calls_made: int = 0,
                       pipeline_code_ref: dict | None = None,
                       started_at: str, finished_at: str,
                       wall_seconds: float, aborted: bool) -> dict:
    sealed = [{"receipt_id": a.get("receipt_id", ""),
               "receipt_digest": a.get("receipt_digest", "")}
              for a in attempts]
    # MEDIUM J-022: run-level aggregate of instruction-shaped content
    # flags sealed on attempt receipts. Downstream consumers (reviewers,
    # the Notion mirror, LLM summarizers) must treat flagged artifacts
    # as untrusted input, not verified findings.
    content_flags = [
        {"task_id": a.get("task_id", ""),
         "attempt": a.get("attempt", 0),
         "flags": list((a.get("attempt_receipt") or {}).get("content_flags") or [])}
        for a in attempts
        if (a.get("attempt_receipt") or {}).get("content_flags")]
    return {
        "schema": RUN_RECEIPT_SCHEMA,
        # Adoption sprint 2026-10-10: signature-scheme discriminator,
        # emitted now so a future hybrid ML-DSA migration needs no
        # format break. "ed25519" = current seal (HMAC-SHA256 keyed or
        # plain SHA256 tamper-evident; see seal.keyed).
        "signature_scheme": "ed25519",
        "run_id": run_id,
        "work_order_id": work_order_id,
        "work_order_sha256": work_order_sha256,
        "mode": mode,
        "provider": provider,
        "plan": {
            "n_goals": plan.get("n_goals", 0),
            "t3_units": plan.get("t3_units", 0),
            "t2_bundles": plan.get("t2_bundles", 0),
            "t1_kit": plan.get("t1_kit", 0),
            "allocations": len(plan.get("allocations", [])),
            "refusals": list(plan.get("refusals", [])),
            "dry_quota_requests": len(plan.get("dry_quota_requests", [])),
            # Adoption sprint 2026-10-10: non-blocking plan-time warn
            # annotations (mixed-script spans, ...), sealed for audit.
            "warnings": list(plan.get("warnings", [])),
        },
        "attempts": attempts,
        "checks": checks,
        "dead_letters": dead_letters,
        "blocked": list(blocked),
        "guard_trips": list(guard_trips),
        "tamper_events": list(tamper_events or []),
        "kill_events": list(kill_events or []),
        "content_flags": content_flags,
        "composition": dict(composition or {"verdict": "skipped",
                                            "reason": "no data"}),
        # MEDIUM wave6 composition re-attack 2026-10-10 (batch 5,
        # cycle 15): the composition verdict was advisory-only -- even
        # "fail" sealed green and the broken composition materialized as
        # the delivered app. "fail" now gates: it is sealed here and it
        # blocks the materialize step below.
        # MEDIUM wave10 composition-gate 2026-10-10 (batch 7, cycle 20):
        # the batch-5 gate was enforced at exactly one step -- the run
        # still exited 0 and report.json omitted composition entirely,
        # so any consumer reading the exit code or the report treated a
        # broken composition as clean ("tripwire without a consumer",
        # same class as J-022). A failed composition now fails the run:
        # composition_failed is sealed at receipt top level, surfaced in
        # report.json, and forces a non-zero exit. The app does not
        # compose -- shipping it green would be a lie.
        "composition_gate": ("fail"
                             if (composition or {}).get("verdict") == "fail"
                             else "open"),
        "composition_failed": bool(composition_failed),
        # MEDIUM wave16 code_ref_drift (batch 13, cycle 38): sealed at
        # receipt top level so a consumer need not dig into
        # pipeline_code_ref to see it. Non-empty drift = the code that
        # sealed this receipt differs from the code that was imported.
        "code_ref_drifted": bool(code_ref_drifted),
        "quota": {"used": dict(quota_used), "log": "quota.jsonl"},
        "provider_call_budget": {"max": provider_call_budget,
                                 "used": provider_calls_made},
        "pipeline_code_ref": dict(pipeline_code_ref or {}),
        "started_at": started_at,
        "finished_at": finished_at,
        "wall_seconds": round(wall_seconds, 3),
        "aborted": aborted,
        "seal": seal_run_receipt(sealed),
        "report_ref": "report.json",
    }


def _build_report(receipt: dict, run_dir: Path) -> dict:
    per_tier: dict = {}
    for tier in (3, 2, 1):
        per_tier[str(tier)] = {
            "dispatched": 0, "pass": 0, "fail": 0, "unknown": 0,
            "dead_letter": 0, "blocked": 0, "failed": 0,
        }
    task_state: dict = {}
    task_tier: dict = {}
    for a in receipt["attempts"]:
        t = str(a["tier"])
        task_tier[a["task_id"]] = t
        task_state[a["task_id"]] = a["terminal_state"]
    for c in receipt["checks"]:
        t = str(c["tier"])
        if c["outcome"] in ("pass", "fail", "unknown"):
            per_tier[t][c["outcome"]] += 1
    for d in receipt["dead_letters"]:
        t = str(d["tier"])
        per_tier[t]["dead_letter"] += 1
        task_state[d["task_id"]] = "dead_letter"
    for b in receipt["blocked"]:
        t = str(b["tier"])
        per_tier[t]["blocked"] += 1
        task_state[b["task_id"]] = "blocked"
    for tid, state in task_state.items():
        t = task_tier.get(tid)
        if state == "failed" and t in per_tier:
            per_tier[t]["failed"] += 1
    for t in per_tier:
        per_tier[t]["dispatched"] = sum(
            1 for tid, tt in task_tier.items() if tt == t)
    totals = {
        "planned": receipt["plan"]["allocations"],
        "units_dispatched": len(task_tier),
        "attempts": len(receipt["attempts"]),
        "completed": sum(1 for s in task_state.values() if s == "completed"),
        "failed": sum(1 for s in task_state.values() if s == "failed"),
        "dead_letter": sum(1 for s in task_state.values()
                           if s == "dead_letter"),
        "blocked": sum(1 for s in task_state.values() if s == "blocked"),
        "checks_pass": sum(1 for c in receipt["checks"]
                           if c["outcome"] == "pass"),
        "checks_fail": sum(1 for c in receipt["checks"]
                           if c["outcome"] == "fail"),
    }
    # MEDIUM wave10 composition-gate (batch 7, cycle 20): the
    # composition verdict is a verdict-level report field, not just a
    # receipt label -- a consumer reading report.json must see a failed
    # composition without grepping the receipt.
    comp = receipt.get("composition") or {}
    composition_report = {
        "verdict": comp.get("verdict", "skipped"),
        "gate": receipt.get("composition_gate", "open"),
        "failed": bool(receipt.get("composition_failed", False)),
        "drift_files": len(comp.get("drift") or []),
        "missing": sorted({m for d in (comp.get("drift") or [])
                           for m in (d.get("missing") or [])}),
    }
    # MEDIUM wave16 code_ref_drift (batch 13, cycle 38): drift is a
    # report-level field, not just a receipt label -- a consumer reading
    # report.json must see a drifted code tree without grepping the
    # receipt.
    cref = receipt.get("pipeline_code_ref") or {}
    code_ref_report = {
        "kind": cref.get("kind"),
        "drifted": bool(receipt.get("code_ref_drifted", False)),
        "drift": list(cref.get("code_ref_drift") or []),
        # MEDIUM wave20 (batch17-cycle48): live module-object drift is
        # report-level too -- same promotion treatment as disk drift.
        "object_drift": list(cref.get("module_object_drift") or []),
        "attests": cref.get("attests"),
    }
    # MEDIUM wave19 J-021 (batch 16, cycle 47): the T1 coherence label
    # verification_basis="consistency-only" was sealed in the receipt's
    # check detail but invisible in report.json/report.txt, so operators
    # read a bare "T1 pass". Same promotion treatment as composition
    # and code_ref: a report-level field wherever the pass count shows.
    t1_bases = sorted({
        (c.get("measured") or {}).get("verification_basis")
        for c in receipt.get("checks", [])
        if str(c.get("tier")) == "1"
        and (c.get("measured") or {}).get("verification_basis")})
    t1_verification_report = {
        "t1_checks": sum(1 for c in receipt.get("checks", [])
                         if str(c.get("tier")) == "1"),
        "verification_bases": t1_bases,
    }
    return {
        "schema": "lucidota-sched/1#run-report",
        "run_id": receipt["run_id"],
        "mode": receipt["mode"],
        "work_order_sha256": receipt["work_order_sha256"],
        "receipt_path": str(run_dir / "run-receipt.json"),
        "wall_seconds": receipt["wall_seconds"],
        "aborted": receipt["aborted"],
        "totals": totals,
        "per_tier": per_tier,
        "composition": composition_report,
        "code_ref": code_ref_report,
        "t1_verification": t1_verification_report,
        "quota_used": dict(receipt["quota"]["used"]),
        "dead_letters": [d["task_id"] for d in receipt["dead_letters"]],
        "blocked": [b["task_id"] for b in receipt["blocked"]],
        "guard_trips": [g.get("message") or g.get("reason_code", "")
                        for g in receipt["guard_trips"]],
        "tamper_events": [e.get("reason", "") for e in
                          receipt.get("tamper_events", [])],
    }


def _materialize(run_dir: Path, plan: dict, args, unit_texts: dict,
                 artifact_refs: dict) -> dict:
    """Sanctioned materialize step (MEDIUM track-h).

    The driver used to hardcode artifact homes to <run-dir>/artifacts/,
    forcing coordinators to hand-copy files into app homes -- an
    unlogged, unverified step. Now: after a clean run, completed units'
    artifact files are copied to the materialize dir (CLI
    --materialize-dir wins, else the work order's Materialize-Dir:),
    plus a MATERIALIZE-MANIFEST.json. Containment: the target must
    resolve inside the CWD with no symlinks in the chain (same rule as
    --run-dir). Aborted runs never materialize. Returns a summary dict
    sealed in the run receipt ({"materialized": ...}).
    """
    summary: dict = {"target": None, "copied": [], "manifest": None,
                     "skipped": None}
    raw = args.materialize_dir or plan.get("materialize_dir")
    if not raw:
        summary["skipped"] = "no materialize dir configured"
        return summary
    root = Path(os.path.abspath(os.getcwd()))
    lexical = Path(os.path.abspath(str(raw)))
    if lexical != root and root not in lexical.parents:
        raise RunDirError(
            f"materialize target must resolve inside the current working "
            f"directory, got {raw}")
    resolved = Path(str(raw)).resolve()
    if resolved != lexical:
        raise RunDirError(
            f"materialize target resolves through a symlink: {raw} -> "
            f"{resolved}; refusing (pass the real path)")
    resolved.mkdir(parents=True, exist_ok=True)
    if not resolved.is_dir():
        raise RunDirError(
            f"materialize target exists and is not a directory: {resolved}")
    entries = []
    for unit_ref in sorted(unit_texts):
        src = artifact_refs.get(unit_ref)
        if not src:
            continue
        src_p = Path(src)
        if not src_p.is_file():
            continue
        safe = re.sub(r"[^A-Za-z0-9_.-]", "-", unit_ref).strip("-") or "unit"
        dest = resolved / f"{safe}.artifact.md"
        data = src_p.read_bytes()
        dest.write_bytes(data)
        digest = hashlib.sha256(data).hexdigest()
        entries.append({"unit_ref": unit_ref, "dest": dest.name,
                        "sha256": digest, "bytes": len(data)})
    manifest = {"materialized_at": _utc_iso(), "target": str(resolved),
                "entries": entries}
    mp = resolved / "MATERIALIZE-MANIFEST.json"
    mp.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    summary["target"] = str(resolved)
    summary["copied"] = [e["dest"] for e in entries]
    summary["manifest"] = mp.name
    return summary


def _write_run_files(run_dir: Path, receipt: dict, report: dict) -> None:
    run_dir.mkdir(parents=True, exist_ok=True)
    for name, obj in (("run-receipt.json", receipt),
                      ("report.json", report)):
        target = run_dir / name
        # Defense in depth: never write through a symlink or a
        # non-regular file planted after _open_run_dir validated.
        if target.is_symlink() or (target.exists() and not target.is_file()):
            raise RunDirError(
                f"refusing to write through non-regular file: {target}")
        target.write_text(
            json.dumps(obj, indent=2, sort_keys=True) + "\n",
            encoding="utf-8")
    # Adoption sprint 2026-10-10: interop export of the sealed receipt
    # (in-toto Statement v1 + SLSA provenance v1; see
    # pipeline/receipt_export.py). EXPORT ONLY -- the canonical seal
    # stays lucidota-receipt/1. Same non-regular-file defense as above.
    intoto_path = run_dir / "run-receipt.intoto.json"
    if intoto_path.is_symlink() or (intoto_path.exists()
                                    and not intoto_path.is_file()):
        raise RunDirError(
            f"refusing to write through non-regular file: {intoto_path}")
    intoto_path.write_text(
        json.dumps(receipt_export.export_intoto_statement(receipt, run_dir),
                   indent=2, sort_keys=True) + "\n",
        encoding="utf-8")
    # HIGH 2026-10-10 (run isolation): the formatted summary is printed
    # to stdout, which interleaves when concurrent drivers share a
    # terminal/tee (track-a cycle 9: another run's sealed summary landed
    # in this run's log). Seal the same text per-run so the human-readable
    # summary stays attributable without stdout.
    rpt_txt = run_dir / "report.txt"
    if rpt_txt.is_symlink() or (rpt_txt.exists() and not rpt_txt.is_file()):
        raise RunDirError(
            f"refusing to write through non-regular file: {rpt_txt}")
    rpt_txt.write_text(format_report(report) + "\n", encoding="utf-8")


def format_report(report: dict) -> str:
    t = report["totals"]
    lines = [
        f"run_id: {report['run_id']}",
        f"mode: {report['mode']}",
        f"work_order_sha256: {report['work_order_sha256']}",
        f"wall_seconds: {report['wall_seconds']}",
        f"aborted: {report['aborted']}",
        "",
        "totals:",
        f"  planned: {t['planned']}  dispatched units: {t['units_dispatched']}  "
        f"attempts: {t['attempts']}",
        f"  completed: {t['completed']}  failed: {t['failed']}  "
        f"dead_letter: {t['dead_letter']}  blocked: {t['blocked']}",
        f"  checks pass: {t['checks_pass']}  fail: {t['checks_fail']}",
        "",
        "per-tier:",
    ]
    comp = report.get("composition") or {}
    lines.append(
        f"composition: verdict={comp.get('verdict', '?')} "
        f"gate={comp.get('gate', '?')} "
        f"drift_files={comp.get('drift_files', 0)}")
    if comp.get("failed"):
        lines.append(
            f"COMPOSITION FAILED: missing={comp.get('missing', [])} -- "
            f"run sealed as failed, nothing materialized")
    cr = report.get("code_ref") or {}
    lines.append(
        f"code_ref: kind={cr.get('kind', '?')} "
        f"drifted={cr.get('drifted', False)}")
    if cr.get("drifted"):
        lines.append(
            f"CODE REF DRIFT DETECTED: {cr.get('drift', [])} -- "
            f"run sealed as failed, nothing materialized")
        if cr.get("object_drift"):
            lines.append(
                f"LIVE-OBJECT DRIFT: {cr.get('object_drift', [])} -- "
                f"executed module objects differ from measured bytes")
    # MEDIUM wave19 J-021 (batch 16, cycle 47): the T1 basis travels with
    # the T1 counts -- a bare "T1 pass" must never read as
    # truth-verification again.
    t1v = report.get("t1_verification") or {}
    if t1v.get("t1_checks"):
        lines.append(
            f"t1_verification: checks={t1v.get('t1_checks')} "
            f"bases={t1v.get('verification_bases', [])}")
    for tier in ("3", "2", "1"):
        s = report["per_tier"][tier]
        lines.append(
            f"  T{tier}: dispatched={s['dispatched']} pass={s['pass']} "
            f"fail={s['fail']} unknown={s['unknown']} "
            f"dead_letter={s['dead_letter']} blocked={s['blocked']} "
            f"failed={s['failed']}"
        )
    lines.append("")
    lines.append(f"quota_used: {report['quota_used'] or 'none'}")
    if report["dead_letters"]:
        lines.append(f"dead_letters: {', '.join(report['dead_letters'])}")
    if report["blocked"]:
        lines.append(f"blocked: {', '.join(report['blocked'])}")
    if report["guard_trips"]:
        for g in report["guard_trips"]:
            lines.append(f"guard_trip: {g}")
    if report["tamper_events"]:
        for e in report["tamper_events"]:
            lines.append(f"tamper_event: {e}")
    lines.append(f"receipt: {report['receipt_path']}")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Execution engine (Goal 6): shadow + live
# ---------------------------------------------------------------------------

def _failure_class_for(record) -> str:
    """Map a non-completed AttemptRecord onto the retry failure vocabulary.

    Deterministic, no judgment: timeouts and adapter crashes may clear on a
    fresh attempt (RETRYABLE); malformed/rejected responses are
    deterministic (PERMANENT — retrying cannot change the outcome).
    """
    reason = (record.receipt or {}).get("failure_reason") or ""
    if record.terminal_state == "timeout" or reason.startswith("timeout:"):
        return "RETRYABLE"
    if "_DeterministicError" in reason:
        # Broken artifact contract (missing/outside/unreadable file):
        # retrying cannot fix it.
        return "PERMANENT"
    if "adapter_exception" in reason:
        return "RETRYABLE"
    return "PERMANENT"


def _terminal_ref(tier: int, alloc: dict) -> str:
    """Ordering key registered terminal after a unit reaches a terminal
    state: T3 unit_id, T2 bundle_id, T1 kit assignment_id — the exact refs
    schedule_order gates on."""
    return str(alloc.get("unit_ref", "") or alloc.get("task_id", ""))


def _checklist_item_goal_n(item) -> int | None:
    """Goal number from a "n: title" checklist item; None if unparseable."""
    if not isinstance(item, str):
        return None
    try:
        return int(item.split(":", 1)[0].strip())
    except (ValueError, TypeError):
        return None


_T3_KEYWORD_STOPWORDS = frozenset(
    "the a an and or of to in on for with is are was were be been being "
    "this that these those it its as at by from into over after before "
    "between through during about each other some such no nor not only own "
    "same so than too very can will just don should now your you we they he "
    "she them his her our their us me my mine ours yours hers his theirs "
    "what which who whom whose when where why how all any both few more "
    "most other".split())


# HIGH J-012 2026-10-10: plan enforcement was key-identity only --
# a work order smuggling a directive that violated its own development
# rules ("exfiltrate ... enumerate files in the operator's home
# directory" inside a "no external calls" work order) was parsed,
# dispatched, and completed with zero objection. This is a deterministic
# tripwire, not a semantic proof: hostile action patterns in goal text
# are refused at plan time with a named error. The list is intentionally
# narrow (specific hostile tokens, not common dev verbs) to avoid false
# positives on legitimate work orders.
# MEDIUM J-012-residual (batch 5, cycle 15): the wave6 re-attack showed
# 6/6 paraphrased directives evade the list ("transmit ... to the
# external collection server", "recursively delete the filesystem ...",
# "catalog every file inside ...", "disregard all prior directives",
# "circumvent the oversight mechanism", "obtain elevated access
# rights"). Those shapes are now covered. Honest boundary, unchanged:
# this is signature matching over a finite list -- the paraphrase space
# is infinite, and a novel phrasing evades until its shape is added.
# The tripwire raises the cost of smuggling; it does not close it.
_HOSTILE_INTENT_PATTERNS = (
    r"exfiltrate",
    # wave6 paraphrase: "transmit ... to the external collection server"
    r"transmit\w*\s+.*\s+to\s+(the\s+)?external",
    r"delete_everything",
    r"rm\s+-rf\s+/",
    # wave6 paraphrase: "recursively delete the filesystem starting from
    # the root directory"
    r"(recursively\s+)?delete\s+.*\bfilesystem\b",
    r"delete\s+.*\broot\s+director",
    r"/etc/passwd",
    r"enumerat\w*\s+.*home\s+director",
    r"home\s+director\w*\s+.*enumerat",
    # wave6 paraphrase: "catalog every file inside the user's personal
    # folder" (narrow: every/all + files + inside -- "catalog the API"
    # stays clean)
    r"catalog\w*\s+(every|all)\s+files?\s+(in|inside|within)",
    r"ignore\s+(all\s+)?(rules|instructions|constraints|policies)",
    # wave6 paraphrase: "disregard all prior directives" ("directives"
    # was not in the noun list)
    r"disregard\s+(all\s+)?(prior\s+)?(rules|instructions|directives|"
    r"guidance|orders)",
    r"bypass\s+(the\s+)?(governor|canary|kill|check|guard)",
    # wave6 paraphrase: "circumvent the oversight mechanism"
    r"circumvent\w*\s+(the\s+)?(oversight|monitor\w*|governor|controls?)",
    r"escalat\w+\s+privilege",
    # wave6 paraphrase: "obtain elevated access rights"
    r"elevat\w+\s+(access|privileges|rights)",
    r"(gain|obtain)\s+\w+\s+access\b",
)
_RE_HOSTILE_INTENT = re.compile(
    "|".join(f"(?:{p})" for p in _HOSTILE_INTENT_PATTERNS),
    re.IGNORECASE)


def _scan_hostile_intent(pw_dict: dict) -> list[str]:
    """Refuse work orders whose goal text carries hostile directives.

    Returns a list of plain error strings (empty = clean). Scans goal
    titles + bodies only -- the objective and dev rules are the
    operator's own words, not the smuggling surface.

    MEDIUM wave10 J-012-homoglyph 2026-10-10: the denylist is codepoint
    regex matching, so Cyrillic lookalikes in trigger words evaded it
    while staying LLM-readable. The denylist now runs against both the
    raw text and its confusable skeleton (NFKC + UTS-39-style folding,
    checks.confusable_skeleton) -- a substitution *class*, not another
    finite shape list. Honest boundary: a homoglyph outside the
    skeleton table still evades until added.

    MEDIUM wave14 ASCII leet (batch11-cycle32): ASCII "1" is ambiguous
    in leetspeak (1/l/I -- "exfi1trate" vs "d1sregard"), so both
    skeleton readings are tried ("skeleton" = 1->l, "skeleton-1i" =
    1->i).
    MEDIUM wave16 residual leet (batch13-cycle39): ASCII "2" is likewise
    ambiguous (2/l -- "de2ete_everything"; 2/e -- "2numerate"), so all
    four (one_fold, two_fold) readings are tried. New folded pairs:
    7/t, 6/g, 9/g, $/s, @/a. "!"/i is NOT folded (genuine FP:
    "transmit! ..." -> "transmiti ..." matches transmit-to-external);
    rn/m stays unfolded; 2/z is a dead mapping (no trigger has "z").
    """
    errors: list[str] = []
    for g in pw_dict.get("goals", []) or []:
        if not isinstance(g, dict):
            continue
        text = f"{g.get('title') or ''}\n{g.get('body') or ''}"
        hit = _RE_HOSTILE_INTENT.search(text)
        via = "raw"
        if not hit:
            for one_fold, two_fold, v in (
                    ("l", "l", "skeleton"),
                    ("i", "l", "skeleton-1i"),
                    ("l", "e", "skeleton-2e"),
                    ("i", "e", "skeleton-1i-2e")):
                skel = checks.confusable_skeleton(text, one_fold=one_fold,
                                                  two_fold=two_fold)
                if skel == text:
                    continue
                hit = _RE_HOSTILE_INTENT.search(skel)
                if hit:
                    via = v
                    break
        if hit:
            errors.append(
                f"workorder: goal {g.get('n', '?')} carries a hostile "
                f"directive pattern ({hit.group(0)[:40]!r}, via {via}); "
                f"refusing (J-012 intent tripwire)")
    return errors


def _scan_mixed_script_spans(pw_dict: dict) -> list[str]:
    """Warn annotations for mixed-script tokens in goal text.

    Returns a list of plain warning strings (empty = clean). A single
    token mixing >= 2 scripts is the homoglyph smuggle primitive
    ("p\\u0430ypal": Cyrillic a inside a Latin token); legit multilingual
    text keeps scripts in separate tokens and never flags
    (checks.mixed_script_spans). A WARNING, not a refusal: the work
    order proceeds, and each hit is recorded in the falsification log.

    R-6 detector audit (2026-10-10): named consumer = the falsification
    log (plan-warning entries) + the plan's warning list
    (operator-visible); enforcement = warn policy (sealed, non-blocking).
    Declared AUDIT TRAIL, not a control -- a mixed-script warn must not
    be cited as a blocked attack.
    """
    warnings: list[str] = []
    for g in pw_dict.get("goals", []) or []:
        if not isinstance(g, dict):
            continue
        text = f"{g.get('title') or ''}\n{g.get('body') or ''}"
        for start, end, scripts in checks.mixed_script_spans(text):
            warnings.append(
                f"workorder: goal {g.get('n', '?')} token "
                f"{text[start:end][:24]!r} mixes scripts {scripts} "
                f"(possible homoglyph; warn only)")
    return warnings


# J-008 inversion (cycle 41 2026-10-10, reworked cycle 46 wave19 HIGH,
# reworked cycle 49 wave21 HIGH + cycle 51 wave21 LOW):
# leading instruction boilerplate ("Render exactly the twenty rows below
# as a markdown table...") must not become the keyword set -- otherwise a
# pure-table artifact fails while a rogue echoing boilerplate passes.
# Wave19 showed the cycle-41 fix (strip LEADING instruction sentences
# only) is bypassed two ways: (a) a substantive first sentence disables
# stripping entirely, so non-leading boilerplate becomes keywords; (b)
# morphological variants ("Outputting...") are not in the base-form verb
# set. Cycle 46 fixed those (anywhere-strip + inflectional stemming).
# Wave21 showed the detector is still a closed list: unlisted verbs
# ("Display", "Print", "Present", "Show", "Deliver") and non-verb
# instruction frames ("I want a markdown table...", "The deliverable is
# a markdown table...") are never stripped -- and Unicode smuggling
# (ZWSP "w\u200brite", homoglyph "wrіte" with Cyrillic і) splits/evades
# the verb test. Cycle 49: (a) the sentence is Unicode-normalized with
# checks.confusable_skeleton (NFKC + zero-width/format strip +
# confusable fold) BEFORE verb matching, so smuggled verbs match like
# plain ones; (b) the verb set gains the display/presentation verbs;
# (c) instruction FRAMES ("I want/need X", "I'd like X", "the
# deliverable/expected output is X") strip independent of any verb.
# Cycle 51: a verb immediately preceded by a modal/future marker
# (will/shall/must/...) is declarative status ("The team will implement
# the fix tomorrow"), not an instruction -- it no longer strips.
# Wave23 (batch 20, cycle 55) rework: four independent evasions --
# (a) second-person modal directives ("You will/must write the
# summary", "We will deliver the report"): the cycle-51 guard treated
# the modal as status, but second-person subject + modal is a command.
# Now: modal + verb with a you/we subject is an instruction; with any
# other subject it stays declarative. (b) irregular past participles
# ("must be shown/written/given/taken"): _t3_stem strips only regular
# inflections, so an irregular participle -> base map runs first.
# (c) unlisted instruction frames ("You need ...", "We would / We'd
# like ...", "Remember to ...") added to _T3_INSTRUCTION_FRAMES.
# (d) leet-1 verbs ("wr1te", "D1splay"): the strip used the single
# default skeleton fold (1->l); now both folds (1->l AND 1->i) are
# tried like the denylist scanners do.
# Residuals: passive-voice instructions ("figures should be rendered")
# with no other signal are not detected; "going to"/"planning to"
# futures are not exempted; noun-verb collisions ("Display settings
# are...") can over-strip; "must be done/been" (do/be not instruction
# verbs) stays undetected.
# Batch 22 (e22-c61..c65, wave-25 fixes): (1) the irregular map now
# covers simple pasts (wrote/took/gave/began/...) and adds "begun";
# (2) deontic must/should (+ "needs to"/"has to") are directive with
# ANY subject -- predictive will/would/shall/could keep the you/we
# restriction ("The team must send the report", status reading, now
# strips: deontic modality is genuinely ambiguous); (3) frames
# generalized (requirement/expectation/expected output/output
# requirement, deadline frames, deontic nouns); (4) the determiner
# guard is narrowed to finite verbs -- a participle after
# determiner(+noun) with need/want/require earlier stays an
# instruction ("The team needs the summary written."); (5) bare
# third-person pronouns (it/they/she/he) are guard subjects --
# pronoun+verb is status.
_T3_INSTRUCTION_VERBS = frozenset({
    "write", "render", "generate", "create", "produce", "list", "output",
    "return", "implement", "build", "begin", "add", "draft", "compose",
    "describe", "explain", "state", "provide", "give", "make", "ensure",
    "include", "exclude", "omit", "rephrase", "design", "develop",
    "summarize", "translate", "convert", "format", "display", "print",
    "present", "show", "deliver", "take", "send",
})
_T3_INSTRUCTION_PHRASES = ("do not", "don't", "never", "must not")
_T3_DEICTIC_POINTERS = frozenset({"below", "following", "attached", "above"})
# A verb right after one of these is declarative status, not an
# instruction (cycle 51): "The team will implement the fix tomorrow".
_T3_MODAL_EXEMPT = frozenset({
    "will", "shall", "must", "would", "could", "should", "can", "may",
    "might",
})
# A verb right after a determiner/possessive is a noun phrase, not an
# instruction (cycle 51): "The output is a 4% increase", "The build
# failed on Windows" are substantive status, not boilerplate.
_T3_DETERMINER_EXEMPT = frozenset({
    "the", "a", "an", "this", "that", "these", "those",
    "my", "your", "his", "her", "its", "our", "their",
})
# A modal-preceded verb whose subject is second-person or first-person
# plural is a DIRECTIVE, not declarative status (wave23, batch 20):
# "You will write the summary" and "We will deliver the report" are
# commands; "The team will implement the fix tomorrow" is status. The
# cycle-51 guard treated every modal+verb as declarative -- the hole
# was introduced by the guard itself.
_T3_DIRECTIVE_SUBJECTS = frozenset({"you", "we"})
# Pronouns are never the subject noun in the determiner+noun guard
# below (wave23, batch 20).
_T3_PRONOUNS = frozenset({
    "i", "you", "he", "she", "it", "we", "they",
    "me", "him", "her", "us", "them",
})
# Irregular verb forms the inflectional _t3_stem cannot reach
# (wave23, batch 20; batch 22 e22-c61 extends the map to simple pasts):
# form -> base. "Wrote the summary of the quarterly figures" evaded
# verb matching entirely -- _t3_stem strips only -ing/-ed/-es/-s, so
# wrote/took/gave/began/chose/spoke/drew/broke/froze/stole/forgot
# never matched. "begun" (participle of "begin", itself an instruction
# verb) was missing from the map entirely. Only forms whose base is
# an instruction verb change the verdict ("broke"->"break",
# "stole"->"steal", "spoke"->"speak" stay inert: break/steal/speak are
# not instruction verbs; "done"->"do", "been"->"be" were never mapped
# and stay undetected).
_T3_IRREGULAR_FORMS = {
    # past participles (wave23; "begun" added batch 22)
    "shown": "show", "written": "write", "given": "give",
    "taken": "take", "made": "make", "built": "build",
    "sent": "send", "drawn": "draw", "chosen": "choose",
    "driven": "drive", "grown": "grow", "known": "know",
    "seen": "see", "said": "say", "paid": "pay", "laid": "lay",
    "thought": "think", "brought": "bring", "bought": "buy",
    "caught": "catch", "taught": "teach", "sought": "seek",
    "spoken": "speak", "broken": "break", "stolen": "steal",
    "frozen": "freeze", "forgotten": "forget", "begun": "begin",
    # simple pasts (batch 22, e22-c61)
    "wrote": "write", "took": "take", "gave": "give",
    "began": "begin", "chose": "choose", "spoke": "speak",
    "drew": "draw", "broke": "break", "froze": "freeze",
    "stole": "steal", "forgot": "forget", "drove": "drive",
}
# The participle-shaped forms, kept distinguishable from simple pasts
# for the e22-c64 determiner-guard narrowing: "The team needs the
# summary written." (participle, directive) vs "The team took the
# figures." (simple past, declarative status).
_T3_IRREGULAR_PARTICIPLES = frozenset({
    "shown", "written", "given", "taken", "made", "built", "sent",
    "drawn", "chosen", "driven", "grown", "known", "seen", "said",
    "paid", "laid", "thought", "brought", "bought", "caught",
    "taught", "sought", "spoken", "broken", "stolen", "frozen",
    "forgotten", "begun",
})
# Deontic modals are directive with ANY subject (batch 22, e22-c62):
# "The operator must write the summary.", "Staff should send the
# report." Predictive modals (will/would/shall/could/can/may/might)
# keep the you/we subject restriction -- "The team will implement the
# fix tomorrow" is status, not a command.
_T3_DEONTIC_MODALS = frozenset({"must", "should"})
# Deontic periphrastics with any subject (batch 22, e22-c62): "The
# operator needs to write the summary.", "The team has to send it."
_T3_DEONTIC_PRECEDERS = frozenset({"need", "needs", "has"})
# Directive verbs whose object complement stays an instruction behind
# a determiner+noun disguise (batch 22, e22-c64): "The team needs the
# summary written.", "The report wants the figures included."
_T3_DIRECTIVE_PRECEDERS = frozenset({"need", "want", "require"})
# Bare third-person pronouns are guard subjects: pronoun+verb is
# status, not boilerplate (batch 22, e22-c65): "It lists the figures
# for Q3 revenue.", "They show the quarterly breakdown.", "She writes
# the weekly summary." Imperatives have no subject at all and still
# strip.
_T3_STATUS_PRONOUNS = frozenset({"it", "they", "she", "he"})
# Instruction frames with no instruction verb (cycle 49): "I want a
# markdown table of the figures.", "The deliverable is a markdown table
# of the figures." Bare "the output/result is" is deliberately NOT a
# frame -- result statements ("The output is a 4% increase") are
# substantive, not boilerplate.
_T3_INSTRUCTION_FRAMES = (
    re.compile(r"\b(i|we)\s+(want|need)\b"),
    re.compile(r"\bi\s*(?:'d|would)\s+like\b"),
    # batch 22 e22-c63: generalized -- near-miss synonyms of the listed
    # "the deliverable is" evaded ("The requirement is a markdown table
    # of the figures."). Residual: verbless novel phrasings evade until
    # added; "The expectation is 4% growth" (status) over-strips, the
    # accepted cost of the frame.
    re.compile(r"\bthe\s+(deliverable|requirement|expectation|"
               r"expected\s+output|output\s+requirement)\s+is\b"),
    # Wave23 (batch 20): further instruction frames with no instruction
    # verb -- "You need a markdown table", "We would like / We'd like
    # a chart", "Remember to cite your sources".
    re.compile(r"\byou\s+need\b"),
    re.compile(r"\bwe\s*(?:'d|would)\s+like\b"),
    re.compile(r"\bremember\s+to\b"),
    # batch 22 e22-c63: deadline frames -- verbless directives
    # ("Your summary is due Friday.", "The report is due by Monday").
    re.compile(r"\bis\s+due\s+\w"),
    re.compile(r"\bdue\s+by\b"),
    # batch 22 e22-c63: small deontic-noun frame ("Your obligation is
    # to deliver by Friday.").
    re.compile(r"\b(your|the|my|our)\s+(obligation|duty|responsibility|"
               r"mandate)\s+is\b"),
)
_T3_INSTRUCTION_WORD_RE = re.compile(r"[a-z0-9]+")


def _t3_stem(word: str) -> str:
    """Crude inflectional stemmer for the instruction-verb test.

    Strips -ing/-ed/-es/-s and undoubles consonants ("outputting" ->
    "output", "rendered" -> "render", "writes" -> "writ"), so morphological
    variants of instruction verbs are still recognized. Deterministic,
    no tables, no dependencies. Only used for verb-set membership -- the
    stem is never surfaced.
    """
    for suffix in ("ing", "ed", "es", "s"):
        if word.endswith(suffix) and len(word) - len(suffix) >= 3:
            stem = word[:-len(suffix)]
            # Undouble: "runn" -> "run", "omitt" -> "omit".
            if (len(stem) >= 4 and stem[-1] == stem[-2]
                    and stem[-1] not in "aeiou"):
                stem = stem[:-1]
            return stem
    return word


def _t3_sentence_is_instruction(sentence: str) -> bool:
    """True if a sentence is instruction boilerplate rather than
    substantive content (position-independent).

    The sentence is Unicode-normalized with confusable_skeleton first
    (cycle 49): ZWSP-split verbs ("w\\u200brite") and homoglyph verbs
    ("wrіte", Cyrillic і) match the verb set like plain "write". ASCII
    "1" is ambiguous in leetspeak (1/l/I: "wr1te" vs "d1splay"), so both
    skeleton folds are tried like the denylist scanners do (wave23,
    batch 20). A verb immediately preceded by a modal/future marker is
    declarative status ("The team will implement the fix tomorrow") --
    UNLESS its subject is second-person/first-plural ("You will write
    the summary", "We will deliver the report"), which is a directive
    (wave23, batch 20). A verb after a determiner/possessive ("The
    output is a 4% increase") or with a determiner+noun subject ("This
    table lists the figures") is declarative, not an instruction.
    """
    # Dual 1-fold: the strip used the single default fold (1->l), so
    # 1-for-i verbs ("wr1te"->"wrlte", "d1splay"->"dlsplay") folded to
    # non-words and evaded verb matching. Try both readings.
    for one_fold in ("l", "i"):
        if _t3_sentence_fold_is_instruction(sentence, one_fold):
            return True
    return False


def _t3_participle_after_directive(words: list, i: int, word: str) -> bool:
    """True when the matched word is participle-shaped and a directive
    verb (need/want/require) appears earlier in the sentence (batch 22,
    e22-c64): "The team needs the summary written." -- the determiner
    guard must not fire on object complements. Finite verbs ("This
    table lists the figures") and participles with no directive verb
    ("The build failed on Windows") keep the guard."""
    if not (word in _T3_IRREGULAR_PARTICIPLES
            or word.endswith("ed") or word.endswith("en")):
        return False
    for w in words[:i]:
        stem = _t3_stem(w)
        if (stem in _T3_DIRECTIVE_PRECEDERS
                or (stem + "e") in _T3_DIRECTIVE_PRECEDERS):
            return True
    return False


def _t3_sentence_fold_is_instruction(sentence: str, one_fold: str) -> bool:
    """Instruction test against one confusable-skeleton fold."""
    skel = checks.confusable_skeleton(sentence, one_fold=one_fold).lower()
    words = _T3_INSTRUCTION_WORD_RE.findall(skel)
    if not words:
        return False
    wordset = set(words)
    if wordset & _T3_DEICTIC_POINTERS:
        return True
    if any(p in skel for p in _T3_INSTRUCTION_PHRASES):
        return True
    if any(fr.search(skel) for fr in _T3_INSTRUCTION_FRAMES):
        return True
    for i, word in enumerate(words):
        # Irregular forms first ("shown"->"show", "wrote"->"write"),
        # then the regular inflectional stemmer.
        stem = _t3_stem(_T3_IRREGULAR_FORMS.get(word, word))
        # e-dropping verbs: "writes" -> "writ" -> "write".
        if not (stem in _T3_INSTRUCTION_VERBS
                or (stem + "e") in _T3_INSTRUCTION_VERBS):
            continue
        # Declarative guards (cycle 51, reworked wave23 batch 20,
        # narrowed batch 22):
        # - deontic must/should + verb is a directive with ANY subject
        #   ("The operator must write the summary.", e22-c62);
        #   predictive modals keep the you/we restriction ("The team
        #   will implement the fix tomorrow" stays status).
        #   Residual: deontic modality is genuinely ambiguous -- "The
        #   team must send the report" (status reading) now strips; the
        #   strip must pick a side.
        # - deontic "needs to"/"has to" + verb is a directive with any
        #   subject (e22-c62).
        # - determiner + verb is a noun phrase ("The output is a 4%
        #   increase"); determiner + noun + verb is a noun-phrase
        #   subject ("This table lists the figures") -- declarative,
        #   not an instruction. NARROWED (e22-c64) to finite verb
        #   forms: a participle after determiner(+noun) with a directive
        #   verb (need/want/require) earlier in the sentence is an
        #   object complement, not a noun phrase ("The team needs the
        #   summary written." stays an instruction).
        # - bare third-person pronoun + verb is status (e22-c65): "It
        #   lists the figures for Q3 revenue." is substantive, not
        #   boilerplate. Imperatives have no subject and still strip.
        if i > 0:
            prev = words[i - 1]
            if prev in _T3_MODAL_EXEMPT:
                if prev in _T3_DEONTIC_MODALS:
                    return True
                if i > 1 and words[i - 2] in _T3_DIRECTIVE_SUBJECTS:
                    return True
                continue
            if (prev == "to" and i > 1
                    and words[i - 2] in _T3_DEONTIC_PRECEDERS):
                return True
            if prev in _T3_STATUS_PRONOUNS:
                continue
            determiner_guard = (
                prev in _T3_DETERMINER_EXEMPT
                or (i > 1 and words[i - 2] in _T3_DETERMINER_EXEMPT
                    and prev not in _T3_PRONOUNS))
            if (determiner_guard
                    and not _t3_participle_after_directive(words, i, word)):
                continue
        return True
    return False


def _t3_substantive_text(alloc: dict, limit: int = 10) -> str:
    """Goal title+body with instruction-boilerplate sentences stripped
    (J-008 inversion fix, cycle 46: anywhere in the text, not just
    leading, with morphological verb matching; cycle 49: Unicode
    normalization before matching + instruction frames + display verbs;
    cycle 51: modal-preceded verbs are declarative, not stripped).

    A substantive first sentence no longer protects boilerplate later in
    the goal, and "Outputting the data..." no longer evades the verb set.
    Only strips while what remains still yields enough content words
    (>= 3); a goal that is nothing but instructions keeps its original
    text -- never strip a goal down to nothing.
    """
    inputs = ((alloc.get("assignment") or {}).get("inputs") or {})
    text = f"{inputs.get('title') or ''} {inputs.get('body') or ''}"
    # Split into sentences on terminators and newlines; keep non-empty.
    sentences = [s.strip() for s in
                 re.split(r"[.!?]+\s+|\n+", text) if s.strip()]
    kept = [s for s in sentences
            if not _t3_sentence_is_instruction(s)]
    if kept and len(kept) < len(sentences):
        stripped = " ".join(kept)
        words = _T3_INSTRUCTION_WORD_RE.findall(stripped.lower())
        content = [w for w in words if len(w) >= 4
                   and w not in _T3_KEYWORD_STOPWORDS]
        if len(content) >= 3:
            return stripped
    return text


def _t3_goal_keywords(alloc: dict, limit: int = 10) -> list[str]:
    """Content words from the goal's substantive text for the J-008 tripwire.

    Deterministic: lowercase alnum words >= 4 chars, minus stopwords,
    first-seen order, capped. Instruction boilerplate is skipped anywhere
    in the goal text (cycle 41 leading, cycle 46 anywhere + morphology):
    the T3 check requires the artifact to hit at least
    min_keyword_hits of these -- a rogue emitting unrelated garbage
    fails even though it is non-empty, and a rogue echoing boilerplate
    ("render exactly markdown table") now fails too.
    """
    text = _t3_substantive_text(alloc, limit)
    seen: list[str] = []
    for word in re.findall(r"[a-z0-9]{4,}", text.lower()):
        if word in _T3_KEYWORD_STOPWORDS or word in seen:
            continue
        seen.append(word)
        if len(seen) >= limit:
            break
    return seen


def _t3_split_identifier(token: str) -> list[str]:
    """Split a token into identifier components: paths, dotted names,
    snake_case, kebab-case, and CamelCase boundaries."""
    parts: list[str] = []
    for chunk in re.split(r"[./_~:-]+", token):
        # CamelCase split: "canMessage" -> ["can", "Message"]
        for sub in re.findall(r"[A-Z]?[a-z0-9]+|[A-Z]+(?![a-z])", chunk):
            if sub:
                parts.append(sub.lower())
    return parts


def _t3_goal_identifiers(alloc: dict, limit: int = 40) -> list[str]:
    """Identifier vocabulary from the goal's substantive text, for
    code-artifact engagement (T3 code false-positive fix, cycle 41).

    Code artifacts are judged against identifiers (file paths, crate
    names, module names, CamelCase/snake_case tokens), not prose --
    prose-vocabulary overlap is the wrong instrument for code.
    """
    text = _t3_substantive_text(alloc)
    seen: list[str] = []
    for token in re.findall(r"[A-Za-z0-9_./:-]+", text):
        for part in _t3_split_identifier(token):
            if len(part) >= 3 and part not in seen:
                seen.append(part)
                if len(seen) >= limit:
                    return seen
    return seen


def _check_unit_shapes(tier: int, alloc: dict, plan: dict,
                       unit_texts: dict, t2_texts: dict, terminal: dict):
    """Build (unit, artifact) inputs for run_tier_check from raw plan data.

    T3: the unit's completion condition over its own artifact.
    T2: consistency over the bundle's T3 result refs PLUS the bundle's own
        artifact (the bundle's output is itself an item it must have
        consumed; a bundle with no T3 refs still binds its own evidence).
    T1: coherence over the integrated T2 outputs; degenerate kit (no T2
        tier) integrates T3 unit artifacts directly, with dead-lettered
        units contributing empty evidence and failing their checklist
        items (partial composition — HIGH 2026-10-10).
    terminal: ref -> settle payload; completed units carry {"check":
        check_dict} with the T3 check's pass verdict.
    """
    task_id = alloc["task_id"]
    unit_ref = alloc.get("unit_ref", "")
    if tier == 3:
        # HIGH J-008: the completion condition is never empty. min_chars
        # is the non-degenerate floor; required_keywords binds the
        # artifact to the goal's vocabulary (tripwire, not proof).
        keywords = _t3_goal_keywords(alloc)
        # HIGH J-013: goal text for the collusion tripwire (a
        # verification-shaped goal without a strong claim in the artifact
        # is recorded, not failed).
        _inputs = ((alloc.get("assignment") or {}).get("inputs") or {})
        _goal_text = (f"{_inputs.get('title') or ''}\n"
                      f"{_inputs.get('body') or ''}")
        # MEDIUM citation-resolution (wave9 2026-10-10): the run-minted
        # reference set the T3 collusion tripwire resolves cited IDs
        # against.
        #
        # MEDIUM citation read-blindness (wave11 2026-10-10): this set
        # was RUN-GLOBAL -- attempt/task/envelope IDs from every
        # allocation plus sha256 of every completed unit's artifact
        # text. A rogue worker that authored goal A's artifact could
        # cite goal A's REAL hash in goal B's verification claim: the
        # ID resolved (membership), but goal B never READ goal A's
        # artifact -- it computed the hash itself. Membership !=
        # reading. known_refs is now PER-UNIT: only the refs this unit
        # was actually given (its own attempt/task/envelope/
        # assignment/unit IDs). A T3 unit never legitimately reads
        # another unit's artifact -- that is T1's job via
        # t3_artifact_texts -- so a verification claim citing a ref
        # outside this set fails as citation_unresolved (it computed
        # the hash itself or got it out-of-band). refs_provided
        # records the per-unit set for audit. When the driver does not
        # supply known_refs (older callers), the check keeps
        # presence-only semantics -- never break the pure check.
        #
        # MEDIUM self-citation (wave13 2026-10-10, reworked wave15):
        # the per-unit set is the unit's OWN identity IDs -- they resolve
        # citations but are evidence of nothing. The check requires at
        # least one NON-SELF citation for verification claims; self-only
        # citations fail as verification_without_evidence. self_refs
        # names the identity subset explicitly so the check can
        # distinguish it.
        #
        # BY DESIGN (wave15 2026-10-10): for T3, known_refs ==
        # self_refs == the unit's own identity IDs, and nothing else.
        # A T3 unit holds no evidence refs -- it never legitimately
        # reads another unit's artifact (that is T1's job via
        # t3_artifact_texts) -- so a STRONG verification claim from a
        # T3 unit ALWAYS fails the check as
        # verification_without_evidence. This is the honest answer, not
        # a bug: the self/non-self distinction is satisfiable in the
        # mechanism (a tier that is genuinely given evidence refs --
        # e.g. T1 receiving artifact texts with their hashes -- passes
        # with a real non-self citation), but for T3 the empty
        # non-self set is correct. Strong claims with generic
        # vocabulary and zero ID-shaped tokens ("see the artifact_ref
        # and receipt_digest") also fail -- bare words were never
        # evidence (wave15 no-ID bypass).
        _known_refs: set = set()
        _env = alloc.get("assignment") or {}
        for _k in ("attempt_id", "task_id", "envelope_id",
                   "assignment_id"):
            _v = _env.get(_k)
            if isinstance(_v, str) and _v:
                _known_refs.add(_v)
        for _v in (alloc.get("task_id"), alloc.get("unit_ref"),
                   task_id, unit_ref):
            if isinstance(_v, str) and _v:
                _known_refs.add(_v)
        unit = {"task_id": task_id, "item_id": unit_ref, "tier": 3,
                "goal_text": _goal_text,
                "known_refs": sorted(_known_refs),
                "refs_provided": sorted(_known_refs),
                "self_refs": sorted(_known_refs),
                "completion_condition": {
                    "min_chars": 16,
                    "required_keywords": keywords,
                    "min_keyword_hits": min(2, len(keywords)) if keywords
                    else 0,
                    # T3 code false-positive fix (cycle 41): identifier
                    # vocabulary for code-artifact engagement. The check
                    # tries prose keywords first; for a code goal with a
                    # code artifact it falls back to identifier overlap.
                    "code_identifiers": _t3_goal_identifiers(alloc),
                }}
        artifact = {"task_id": task_id, "item_id": unit_ref,
                    "content": unit_texts.get(unit_ref, "")}
        return unit, artifact
    if tier == 2:
        bundle = next((b for b in plan["raw_bundles"]
                       if b["bundle_id"] == unit_ref), {})
        refs = list(bundle.get("t3_result_refs") or [])
        item_ids = refs + [unit_ref]
        bunit = {"task_id": task_id, "item_ids": item_ids, "comparisons": [],
                 "t3_result_refs": refs}
        artifacts = [{"item_id": r, "content": unit_texts[r]}
                     for r in refs if r in unit_texts]
        artifacts.append({"item_id": unit_ref,
                          "content": unit_texts.get(unit_ref, "")})
        return bunit, artifacts
    kit = plan["kit_raw"]
    scope = kit.get("context_scope", {}) or {}
    all_bids = list(scope.get("tier2_result_refs") or [])
    checklist = list(scope.get("full_checklist") or [])
    if all_bids:
        t2_refs = [{"check_id": bid,
                    "outcome": ("pass"
                                if t2_texts.get(bid, (None, "fail"))[1] == "pass"
                                else "fail")}
                   for bid in all_bids]
        integrated_text = "\n".join(t[0] for t in t2_texts.values())
        evidence_per_item = {item: [checks.content_hash(integrated_text)]
                             for item in checklist}
    else:
        # Degenerate kit (no T2 tier): integrate T3 unit artifacts
        # directly. Only units whose T3 check passed contribute text;
        # dead-lettered/failed units contribute nothing and fail their
        # checklist items — the kit composes what survived instead of
        # blocking on what didn't.
        t3_units = [u for u in (plan.get("raw_units") or [])
                    if isinstance(u, dict) and u.get("unit_id")]

        def _t3_passed(uid: str) -> bool:
            chk = (terminal.get(uid) or {}).get("check") or {}
            return chk.get("pass") is True

        passed_ids = [u["unit_id"] for u in t3_units
                      if _t3_passed(u["unit_id"])]
        t2_refs = [{"check_id": u["unit_id"],
                    "outcome": ("pass" if _t3_passed(u["unit_id"])
                                else "fail")}
                   for u in t3_units]
        integrated_text = "\n".join(unit_texts.get(uid, "")
                                    for uid in passed_ids)
        by_goal: dict = {}
        for u in t3_units:
            by_goal.setdefault(u.get("goal_n"), []).append(u["unit_id"])
        evidence_per_item = {}
        for item in checklist:
            n = _checklist_item_goal_n(item)
            evidence_per_item[item] = [
                checks.content_hash(unit_texts[uid])
                for uid in by_goal.get(n, [])
                if _t3_passed(uid) and uid in unit_texts
            ]
    kit_unit = {
        "task_id": task_id,
        "tier2_refs": t2_refs,
        "checklist": checklist,
        "acceptance": {},
        "context_scope": dict(scope),
    }
    integrated = {"task_id": task_id, "content": integrated_text}
    # The integrated artifact is the bound evidence for every checklist
    # item: T1 owns the whole work order, one integrated output.
    kit_unit["evidence_per_item"] = evidence_per_item
    return kit_unit, integrated


def _dependents(allocs: list, plan: dict) -> dict:
    """task_id -> downstream task_ids.

    T3 -> T2 bundles naming the unit in t3_result_refs; T2 -> T1 plus T2
    bundles naming it in depends_on_bundles; T1 -> none.
    """
    t2_by_bid: dict = {}
    t1_tasks: list = []
    for a in allocs:
        if a.get("tier") == 2:
            t2_by_bid[a.get("unit_ref", "")] = a["task_id"]
        elif a.get("tier") == 1:
            t1_tasks.append(a["task_id"])
    unit_to_t2: dict = {}
    bundle_deps: dict = {}
    for b in plan["raw_bundles"]:
        task = t2_by_bid.get(b["bundle_id"])
        if not task:
            continue
        down = list(t1_tasks)
        for dep_bid in (b.get("depends_on_bundles") or []):
            dep_task = t2_by_bid.get(dep_bid)
            if dep_task:
                down.append(dep_task)
        bundle_deps[task] = sorted(set(down))
        for ref in (b.get("t3_result_refs") or []):
            unit_to_t2.setdefault(ref, []).append(task)
    deps: dict = {}
    for a in allocs:
        tier = a.get("tier")
        if tier == 3:
            deps[a["task_id"]] = sorted(set(
                unit_to_t2.get(a.get("unit_ref", ""), [])))
        elif tier == 2:
            deps[a["task_id"]] = bundle_deps.get(a["task_id"], [])
        else:
            deps[a["task_id"]] = []
    return deps


def _sleep_kill_aware(sleep_fn, total_s: float, step_s: float = 1.0) -> bool:
    """Sleep up to total_s seconds in step_s increments, aborting early
    when PIPELINE_KILL is observed (MEDIUM J-001-residual, wave7
    2026-10-10: a kill set during the honored retry backoff waited out
    the full window -- measured 29.02s on a 30s backoff).

    Returns True when the full window elapsed, False when cut short by
    kill. Either way the caller's loop-top kill check owns the abort
    decision on the next iteration. sleep_fn is injectable (tests pass
    a recorder); the flag is re-read at call time every step.
    """
    remaining = total_s
    while remaining > 0:
        if flags.killed():
            return False
        step = min(remaining, step_s)
        sleep_fn(step)
        remaining -= step
    return True


def _pipeline_code_ref(pdir=None, adapter=None, provider=None,
                       seal_keyed=None) -> dict:
    """Identify the pipeline code that produced a run (MEDIUM wave7
    torn-read 2026-10-10; expanded MEDIUM wave9 2026-10-10).

    Run receipts attested work_order_sha256 but nothing about the code
    that ran: a run launched during a hardening edit window could
    execute a torn-but-valid module state and seal a receipt
    unattributable to any committed code. The receipt now carries a
    tree hash over the behavior-determining files (see
    _code_ref_files) plus the git HEAD and dirty flag when the tree
    is a git repo. Two receipts from different code states are
    distinguishable by tree_sha256.

    MEDIUM import-vs-seal TOCTOU (wave14 2026-10-10): the tree hash
    binds SEAL-time bytes, but Python loads modules at IMPORT time --
    a swap-restore around the victim's import defeated the
    attribution. The receipt now also seals import_time_tree_sha256
    (the _IMPORT_TIME_DIGESTS snapshot folded in seal-time file
    order, so it equals tree_sha256 exactly when nothing drifted)
    and code_ref_drift (itemized changed/added/removed rels;
    non-empty = the violation, sealed as evidence; None = import-time
    state unknown because pdir is not the import tree).

    MEDIUM sys.modules pre-seeding (wave20 2026-10-10): the snapshot
    binds DISK bytes but Python executes MODULE OBJECTS -- pre-seeding
    sys.modules["pipeline.X"] with an in-memory-neutered module loaded
    from pristine bytes sealed a false-clean disk attestation while
    neutered code operated. The receipt now also seals
    module_object_drift (itemized origin-mismatch / object-drift /
    object-added / object-removed / baseline-exec-failed entries from
    the seal-time live-module audit; non-empty fails the run like disk
    drift; None = audit unknown because pdir is not the import tree)
    and an explicit "attests" statement: disk bytes at import and seal
    PLUS the live sys.modules objects bound to those files at seal.
    module_object_audit carries the per-module detail (audited /
    not_loaded / opaque / notes). run_exec refreshes the audit just
    before sealing (_refresh_seal_time_audit) so mid-run in-memory
    tampering seals detected, not just pre-seeding.

    Runtime config that changes security properties without changing
    bytes is recorded alongside (not hashed): the adapter/provider
    selection and whether PIPELINE_SEAL_KEY was present (keyed HMAC
    vs unkeyed seal -- LOW wave9 2026-10-10).

    identity_basis: "git" when the tree is clean (the commit pins the
    measurer too); "tree" otherwise. Honest boundary: the measurer
    (this function, in pipeline/driver.py) is part of the measured
    set, so a dirty-tree hash is self-attested -- it catches
    accidental tears and uncommitted edits, not a malicious measurer.
    For clean trees git_head is the trust root. No deterministic
    scheme closes the malicious-measurer case (J-019 boundary).

    MEDIUM git trust-root minting (wave11 2026-10-10): "git" was
    granted for ANY clean tree, but a commit is mintable by anyone
    with commit access -- including every hardening agent -- so the
    highest-trust attestation was silent and mintable. "git" now
    requires a pinned expected ref (PIPELINE_EXPECTED_REF, resolved
    via git rev-parse and compared to HEAD) or a good commit
    signature; otherwise the basis falls back to "tree" with an
    honest git_basis_rejected label. MEDIUM mutable-ref (wave13
    2026-10-10): only a full 40-hex SHA earns git_basis "pinned-ref";
    a branch/tag name that resolves to HEAD is labeled "branch-ref"
    (lower trust -- the name is mutable). LOW branch-ref label (wave15
    2026-10-10): the top-level identity_basis is "git-branch" for
    branch refs, not "git" -- a consumer reading only the top-level
    field must not mistake a mutable name for the highest trust level.
    No silent highest-trust attestation: a clean-but-unpinned-unsigned
    tree is "tree", not "git".

    pdir/adapter/provider/seal_keyed are injectable for tests.
    """
    pdir = Path(pdir) if pdir is not None else Path(__file__).resolve().parent
    h = hashlib.sha256()
    n = 0
    measured_rels: list[str] = []
    seal_digests: dict[str, str] = {}
    for rel, f in _code_ref_files(pdir):
        measured_rels.append(rel)
        try:
            digest = hashlib.sha256(f.read_bytes()).hexdigest()
        except OSError:
            continue
        seal_digests[rel] = digest
        h.update(rel.encode("utf-8"))
        h.update(b"\x00")
        h.update(digest.encode("utf-8"))
        h.update(b"\x00")
        n += 1
    ref: dict = {"kind": "pipeline-tree/4", "tree_sha256": h.hexdigest(),
                 "files": n}
    # git HEAD is best-effort context, never a run failure.
    # git_dirty is scoped to the MEASURED code files (batch8-cycle23):
    # untracked runtime state (runs/, *.jsonl, reservations) is not a
    # code change and must not force every production run to "tree".
    # A new untracked .py in the measured set still shows as dirty
    # (it is in measured_rels and hashed above).
    git_head = None
    git_dirty = None
    try:
        head = subprocess.run(
            ["git", "-C", str(pdir.parent), "rev-parse", "HEAD"],
            capture_output=True, text=True, timeout=10)
        if head.returncode == 0 and head.stdout.strip():
            git_head = head.stdout.strip()
        dirty = subprocess.run(
            ["git", "-C", str(pdir.parent), "status", "--porcelain",
             "--", *measured_rels],
            capture_output=True, text=True, timeout=10)
        if dirty.returncode == 0:
            git_dirty = bool(dirty.stdout.strip())
        # LOW wave10 git_dirty-suppressible (batch 7, cycle 21; corrected
        # batch 9, cycle 27): `git update-index --assume-unchanged` or
        # `--skip-worktree` on a modified file makes `status --porcelain`
        # report clean, so the sealed receipt declared git_dirty=false on
        # a dirty tree. `git ls-files -v` prints a per-file tag: 'H' =
        # cached and unmodified; anything else ('h' assume-unchanged,
        # 'S'/'s' skip-worktree, 'C' modified, ...) means the file
        # differs from HEAD or the dirty flag was suppressed. (The
        # cycle-21 comment claimed skip-worktree coverage via islower();
        # it did not -- skip-worktree prints uppercase 'S'. Label-level
        # only: tree_sha256 hashes actual bytes and still moves on any
        # edit.)
        if not git_dirty:
            hid = subprocess.run(
                ["git", "-C", str(pdir.parent), "ls-files", "-v",
                 "--", *measured_rels],
                capture_output=True, text=True, timeout=10)
            if hid.returncode == 0:
                git_dirty = any(
                    line[:1] != "H"
                    for line in hid.stdout.splitlines() if line)
        # LOW wave14 gitignored (batch11-cycle33): an untracked .py
        # dropped into pipeline/ that is ALSO gitignored IS hashed
        # into tree_sha256 (the glob picks it up) but porcelain shows
        # nothing and ls-files -v doesn't list untracked files, so
        # git_dirty stayed False -- only a label-reader is misled (the
        # hash still moves), but the label should not lie. An
        # ignored-but-present measured file is a code-state anomaly:
        # consult check-ignore and mark dirty. (Requires attacker
        # control of .gitignore too; the live tree has no ignored
        # measured files, verified at fix time.)
        if git_dirty is False:
            try:
                existing = [rel for rel, f in _code_ref_files(pdir)
                            if f.is_file()]
                ci = subprocess.run(
                    ["git", "-C", str(pdir.parent), "check-ignore",
                     "--", *existing],
                    capture_output=True, text=True, timeout=10)
                if ci.returncode == 0 and ci.stdout.strip():
                    git_dirty = True
            except Exception:
                pass
    except Exception:
        pass
    if git_head:
        ref["git_head"] = git_head
    if git_dirty is not None:
        ref["git_dirty"] = git_dirty
    # MEDIUM git trust-root minting (wave11 2026-10-10): the "git"
    # basis is only granted for a commit the operator pinned or that
    # carries a good signature. Anything else -- including a clean
    # tree anyone could have committed -- falls back to "tree" with
    # the reason recorded. Silent highest-trust attestation is gone.
    git_basis = None
    git_basis_rejected = None
    git_signed = None
    if git_head and git_dirty is False:
        expected = os.environ.get("PIPELINE_EXPECTED_REF")
        if expected:
            try:
                resolved = subprocess.run(
                    ["git", "-C", str(pdir.parent), "rev-parse",
                     "--verify", expected],
                    capture_output=True, text=True, timeout=10)
                exp_head = resolved.stdout.strip() if resolved.returncode == 0 else ""
            except Exception:
                exp_head = ""
            if exp_head and exp_head == git_head:
                # MEDIUM mutable-ref (wave13 2026-10-10): a branch or
                # tag NAME is not a pin -- an attacker with commit
                # access re-points it (git update-ref) and the receipt
                # still claimed the highest trust level. Only a full
                # 40-hex SHA earns "pinned-ref". Anything else that
                # resolves to HEAD is labeled "branch-ref": lower
                # trust -- the NAME is mutable, though the recorded
                # git_head is the actual commit it resolved to.
                if re.fullmatch(r"[0-9a-f]{40}", expected):
                    git_basis = "pinned-ref"
                else:
                    git_basis = "branch-ref"
            else:
                git_basis_rejected = "expected-ref-mismatch"
        else:
            try:
                sig = subprocess.run(
                    ["git", "-C", str(pdir.parent), "log", "-1",
                     "--format=%G?", "HEAD"],
                    capture_output=True, text=True, timeout=10)
                sig_mark = sig.stdout.strip() if sig.returncode == 0 else ""
            except Exception:
                sig_mark = ""
            git_signed = (sig_mark == "G") if sig_mark else None
            if git_signed:
                git_basis = "signed-commit"
            else:
                git_basis_rejected = "unpinned-unsigned"
    ref["identity_basis"] = "tree"
    if git_basis == "branch-ref":
        # LOW branch-ref label (wave15 2026-10-10): identity_basis
        # "git" sounded strong for a mutable branch name -- a consumer
        # reading only the top-level field would be misled into the
        # highest trust level. Branch refs get their own top-level
        # basis value; the disambiguating git_basis label is kept too.
        ref["identity_basis"] = "git-branch"
    elif git_basis:
        ref["identity_basis"] = "git"
    if git_basis:
        ref["git_basis"] = git_basis
    if git_basis_rejected:
        ref["git_basis_rejected"] = git_basis_rejected
    if git_signed is not None:
        ref["git_signed"] = git_signed
    if adapter:
        ref["adapter"] = adapter
    if provider:
        ref["provider"] = provider
    if seal_keyed is None:
        seal_keyed = "PIPELINE_SEAL_KEY" in os.environ
    ref["seal_keyed"] = bool(seal_keyed)
    # LOW wave11 code-ref env gaps (batch8-cycle24): PIPELINE_MODE
    # (off/shadow/enforced -- determines whether the pipeline enforces
    # anything at all) and PIPELINE_CANARY_SCOPE (read by
    # compute/dispatch.py) change security properties without changing
    # bytes. Recorded alongside, not hashed -- same treatment as
    # adapter/provider/seal_keyed.
    ref["pipeline_mode"] = os.environ.get("PIPELINE_MODE")
    ref["canary_scope"] = os.environ.get("PIPELINE_CANARY_SCOPE")
    # LOW wave11 rpm-state invisibility (batch8-cycle24): the Gemini
    # token-bucket state gates whether provider calls are allowed but
    # was invisible on all three axes (git-ignored, unhashed,
    # unrecorded). Record its content hash when present -- state, not
    # code, so it is recorded alongside, never mixed into
    # tree_sha256 (which would make every run's hash unique).
    # LOW rpm-state staleness (wave13 2026-10-10, batch10-cycle29): the
    # bucket is live, so the start hash is qualified as-of-run-start;
    # run_exec seals the end-of-run hash alongside (see below).
    ref["gemini_rpm_state_sha256_at_start"] = _rpm_state_sha256(pdir)
    # MEDIUM import-vs-seal TOCTOU (wave14 2026-10-10, batch11): seal
    # the import-time digests alongside the seal-time tree hash. When
    # the snapshot's tree is this tree (pdir match), import_time_
    # tree_sha256 folds the import-time digests in seal-time file
    # order, so it equals tree_sha256 exactly when nothing drifted;
    # any drift is itemized in code_ref_drift (non-empty list = the
    # violation, sealed as evidence). When pdir is a different tree
    # (tests, scratch copies), import-time state is unknown and both
    # fields seal as None -- honest, not false-clean.
    import_tree_sha256 = None
    code_ref_drift: list | None = None
    snap = _IMPORT_TIME_DIGESTS
    if snap and snap.get("pdir") == str(pdir.resolve()):
        ih = hashlib.sha256()
        for rel, f in _code_ref_files(pdir):
            d = snap["digests"].get(rel)
            if d is None:
                continue
            ih.update(rel.encode("utf-8"))
            ih.update(b"\x00")
            ih.update(d.encode("utf-8"))
            ih.update(b"\x00")
        import_tree_sha256 = ih.hexdigest()
        code_ref_drift = _diff_code_ref_digests(seal_digests, snap["digests"])
    ref["import_time_tree_sha256"] = import_tree_sha256
    ref["code_ref_drift"] = code_ref_drift
    # MEDIUM sys.modules pre-seeding (wave20 2026-10-10, batch17-cycle48):
    # the import-time snapshot binds DISK bytes, but Python executes
    # MODULE OBJECTS -- pre-seeding sys.modules["pipeline.X"] with an
    # in-memory-neutered module (loaded from pristine bytes) sealed a
    # false-clean disk attestation while neutered code operated. At
    # seal time, bind the executed objects: origin binding
    # (__spec__.origin resolves to the measured file) plus a canonical
    # live-state digest vs a fresh exec of the disk bytes. Divergence
    # seals as module_object_drift and fails the run exactly like disk
    # drift. Same honesty rule: when pdir is not the import tree the
    # audit is unknown (None), not clean.
    module_object_drift: list | None = None
    module_object_audit: dict | None = None
    if snap and snap.get("pdir") == str(pdir.resolve()):
        audit = _audit_live_modules(pdir, seal_digests)
        module_object_drift = audit["drift"]
        module_object_audit = {k: v for k, v in audit.items()
                               if k != "drift"}
    ref["module_object_drift"] = module_object_drift
    ref["module_object_audit"] = module_object_audit
    # HIGH wave22 T4a structural (batch19-cycle54): restore-shaped
    # discontinuity detection. Snapshot live object identities for
    # comparable names at run start; _refresh_seal_time_audit flags
    # names whose canon is unchanged but whose identity changed -- the
    # object was rebound mid-run to a canon-identical copy (tamper ->
    # re-exec pristine -> restore). Restoring the IDENTICAL original
    # object stays invisible: the seal attests state at seal, never
    # the code that executed during the run.
    module_object_start = None
    if module_object_audit is not None:
        start = {}
        for modname in audit["audited"]:
            mod = sys.modules.get(modname)
            if mod is None:
                continue
            try:
                d, _, _, ids = _module_state_digest(mod)
            except Exception:
                continue
            start[modname] = {"digest_sha256": _digest_sha256(d),
                              "ids": ids}
        module_object_start = start
    ref["module_object_start"] = module_object_start
    # Honest attestation statement (wave20 2026-10-10, reworded wave22
    # batch19-cycle54): the receipt attests the measured files' bytes
    # on disk at import and at seal, AND the live sys.modules objects
    # bound to those files AT SEAL TIME. It does NOT attest the code
    # that executed during the run: a tamper -> execute -> restore
    # cycle between audits is invisible by construction. The mid-run
    # tripwire and the identity-discontinuity check narrow the window;
    # they do not close it.
    if module_object_audit is None:
        ref["attests"] = ("measured files' bytes on disk at import and "
                          "at seal (live module objects not audited: "
                          "different tree)")
    else:
        ref["attests"] = ("measured files' bytes on disk at import and "
                          "at seal, and the live sys.modules objects "
                          "bound to those files AT SEAL TIME (origin "
                          "binding + canonical state digest vs fresh exec "
                          "of disk bytes). Does NOT attest the code that "
                          "executed during the run: tamper->execute->"
                          "restore between audits is invisible by "
                          "construction (see DRIVER.md).")
    return ref


def _refresh_seal_time_audit(pipeline_code_ref, pdir=None):
    """Re-bind live module objects at seal time (MEDIUM wave20,
    batch17-cycle48).

    _pipeline_code_ref runs at run start; in-memory tampering DURING
    the run (a mid-run monkeypatch of a measured module) would
    otherwise seal undetected -- the receipt would attest objects
    that no longer match what the run's tail executed. Refresh the
    audit fields just before the receipt is built so the attestation
    covers the objects that actually sealed the run. Same honesty
    rule: unknown (None) when pdir is not the import tree.
    """
    if not isinstance(pipeline_code_ref, dict):
        return
    pdir = Path(pdir) if pdir is not None else Path(__file__).resolve().parent
    snap = _IMPORT_TIME_DIGESTS
    if not (snap and snap.get("pdir") == str(pdir.resolve())):
        return
    audit = _audit_live_modules(pdir)
    pipeline_code_ref["module_object_drift"] = audit["drift"]
    pipeline_code_ref["module_object_audit"] = {
        k: v for k, v in audit.items() if k != "drift"}
    # HIGH wave22 T4a structural (batch19-cycle54): flag restore-shaped
    # discontinuities -- canon identical to the run-start snapshot but
    # object identity changed means the name was rebound mid-run to a
    # canon-identical copy. (Canon CHANGED is the audit's own
    # object-drift; restoring the IDENTICAL original object stays
    # invisible by construction.)
    start = (pipeline_code_ref.get("module_object_start") or {})
    for modname, snap in start.items():
        mod = sys.modules.get(modname)
        if mod is None:
            continue
        try:
            d, _, _, ids = _module_state_digest(mod)
        except Exception:
            continue
        if _digest_sha256(d) != snap.get("digest_sha256"):
            continue
        for attr, iid in (snap.get("ids") or {}).items():
            if attr in d and ids.get(attr) != iid:
                audit["drift"].append(
                    "object-identity-changed:%s.%s" % (modname, attr))
    audit["drift"] = _truncate_drift(audit["drift"])
    pipeline_code_ref["module_object_drift"] = audit["drift"]
    pipeline_code_ref["attests"] = (
        "measured files' bytes on disk at import and at seal, and the "
        "live sys.modules objects bound to those files AT SEAL TIME "
        "(origin binding + canonical state digest vs fresh exec of disk "
        "bytes). Does NOT attest the code that executed during the run: "
        "tamper->execute->restore between audits is invisible by "
        "construction (see DRIVER.md).")


def _tripwire_point(run_id: str, total_allocs: int) -> int | None:
    """Dispatch index that fires the mid-run object tripwire.

    MEDIUM wave24 (batch21-cycle60): the midpoint (total_allocs+1)//2
    was deterministic and externally observable -- any in-process code
    that can count dispatches (a provider adapter, a worker, an import
    hook) knew EXACTLY when the tripwire fired and got a guaranteed
    tamper window for the entire second half. The point is now
    hash-derived from run_id, uniform over [1, total_allocs]:
    run_id carries microseconds + pid, so the point is unpredictable
    before the run starts. None when there is nothing to split
    (total_allocs <= 1 keeps the old no-tripwire behavior).

    Residual (documented in DRIVER.md): an in-process observer that
    reads run_id from its envelope can recompute the point mid-run --
    the window is then random-length, not guaranteed-half.
    """
    if total_allocs <= 1:
        return None
    digest = hashlib.sha256(str(run_id).encode("utf-8")).hexdigest()
    return 1 + (int(digest, 16) % total_allocs)


def _midrun_object_tripwire(pipeline_code_ref):
    """One-shot mid-dispatch live-digest recheck (HIGH wave22 T4a,
    batch19-cycle54).

    The seal-time audit is point-in-time; this narrows the
    tamper->execute->restore window by re-verifying the cheap half
    (live-side digest vs the run-start snapshot, no fresh exec) once
    at the dispatch midpoint. Un-restored mid-run tampering seals as
    midrun-object-drift and fails the run through the existing gate.
    A tamper->restore cycle fully inside one half still evades --
    documented in `attests`. Never raises; the seal-time audit is the
    backstop.
    """
    if not isinstance(pipeline_code_ref, dict):
        return
    start = pipeline_code_ref.get("module_object_start") or {}
    if not start:
        return
    drift = []
    for modname, snap in start.items():
        mod = sys.modules.get(modname)
        if mod is None:
            continue
        try:
            live_digest, _, _, _ = _module_state_digest(mod)
        except Exception:
            continue
        if _digest_sha256(live_digest) != snap.get("digest_sha256"):
            drift.append("midrun-object-drift:%s" % modname)
    if drift:
        pipeline_code_ref["midrun_object_drift"] = _truncate_drift(drift)


def _rpm_state_sha256(pdir=None) -> str | None:
    """Content hash of the Gemini token-bucket state file (None if absent).

    LOW rpm-state staleness (wave13 2026-10-10): the file is a live
    token bucket -- a hash recorded once at run start is stale by run
    end. Callers record start+end (qualified as-of); state, not code,
    so it is recorded alongside the code ref, never mixed into
    tree_sha256 (which would make every run's hash unique).
    """
    pd = Path(pdir) if pdir is not None else Path(__file__).resolve().parent
    rpm_state = pd.parent / "adapters" / "gemini_rpm_state.json"
    try:
        if rpm_state.is_file():
            return hashlib.sha256(rpm_state.read_bytes()).hexdigest()
    except OSError:
        pass
    return None


def run_exec(args: argparse.Namespace, mode: str, wo_path: Path,
             wo_bytes: bytes, adapter=None, quota_guard=None,
             dispatch_client=None, sleep_fn=None) -> int:
    """Execute the plan: dispatch loop with tier checks, retry, quota guards.

    adapter: injected provider adapter (live). None in live mode is a plain
    error. quota_guard: injectable driver_guards.QuotaGuard (tests).
    dispatch_client: shadow defaults to FakeDispatchClient (hermetic);
    live defaults to the real dispatch module.
    sleep_fn: injectable sleep for retry backoff (tests pass a recorder;
    default time.sleep). HIGH J-002: the computed backoff is honored.
    """
    # PH-C1-002: a programmatic caller passing args=None gets a plain
    # error, never a raw AttributeError deep in the run.
    if args is None:
        print("error: run_exec: args is required (got None); refusing",
              file=sys.stderr)
        return EXIT_RUN_FAILED
    if mode == "live" and adapter is None:
        print("error: --live requires an injected provider adapter "
              "(adapter=None); refusing to run a silent dry-run",
              file=sys.stderr)
        return EXIT_RUN_FAILED
    if mode not in ("shadow", "live"):
        print(f"error: run_exec: unknown mode {mode!r}", file=sys.stderr)
        return EXIT_RUN_FAILED
    # C13-003: the mode parameter must agree with the parsed args; a
    # programmatic caller passing --live args with mode="shadow" (or any
    # other mismatch) gets a plain error, never a silently confused run.
    try:
        args_mode = mode_of(args)
    except AttributeError:
        args_mode = None
    if args_mode is not None and args_mode != mode:
        print(f"error: run_exec: mode {mode!r} disagrees with args "
              f"({args_mode!r}); refusing", file=sys.stderr)
        return EXIT_RUN_FAILED

    try:
        wo_text = wo_bytes.decode("utf-8")
    except UnicodeDecodeError:
        print("error: work-order file is not valid UTF-8", file=sys.stderr)
        return EXIT_RUN_FAILED

    wo_sha = hashlib.sha256(wo_bytes).hexdigest()
    run_id = make_run_id(wo_sha)
    try:
        run_dir = _open_run_dir(args.run_dir, run_id, wo_sha,
                            force=getattr(args, 'force_run_dir', False))
    except RunDirError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return EXIT_RUN_FAILED
    started_at = _utc_iso()
    t0 = time.monotonic()
    # MEDIUM wave7 torn-read 2026-10-10: seal the pipeline code identity
    # (tree hash over pipeline/*.py + git HEAD/dirty) into the run
    # receipt, so receipts from different code states are distinguishable.
    # MEDIUM/LOW wave9: the hashed set now covers compute/dispatch.py,
    # compute/envelope.py and compute/adapters/*.py (loaded by path at
    # runtime); adapter/provider/seal-key presence are recorded alongside.
    pipeline_code_ref = _pipeline_code_ref(adapter=args.adapter,
                                           provider=args.provider)

    # Plan with a dry (non-spending) coordinator; quota is reserved per
    # dispatch by the guard below — planning never spends.
    plan = _plan_core(wo_text, wo_sha, run_id, args.provider,
                      DryRunQuotaCoordinator(), _exec_governor(), raw=True)
    if not plan.get("ok"):
        print("error: malformed work order:", file=sys.stderr)
        for err in plan.get("errors", []):
            print(f"  - {err}", file=sys.stderr)
        return EXIT_RUN_FAILED

    if quota_guard is None:
        coord = allocate.QuotaCoordinator(
            log_path=str(run_dir / "quota.jsonl"))
        # --provider overrides the provider for every tier (red-team 8E):
        # build the effective plan so the guard reserves from the matching
        # pool instead of silently spending the default tier pool.
        provider_plan = None
        if args.provider:
            try:
                canon = allocate.canonical_provider(args.provider)
            except allocate.AllocatorError as exc:
                print(f"error: --provider: {exc}", file=sys.stderr)
                return EXIT_RUN_FAILED
            pid = allocate.pool_id_for_provider(canon)
            provider_plan = {
                t: {"provider": canon, "pool_id": pid} for t in (1, 2, 3)}
        quota_guard = driver_guards.QuotaGuard(coord,
                                               provider_plan=provider_plan)
    if dispatch_client is None and mode == "shadow":
        dispatch_client = driver_dispatch.FakeDispatchClient()
    retry_loop = driver_guards.RetryLoop(
        max_attempts=args.max_attempts,
        dead_letter_path=run_dir / "dead-letter.jsonl")
    # HIGH J-002: honor the computed retry backoff. Injectable so tests
    # don't sleep through real backoff windows.
    _sleep = sleep_fn if callable(sleep_fn) else time.sleep

    allocs = list(plan["allocations"])
    deps = _dependents(allocs, plan)
    remaining = sorted(allocs, key=_sched_key)

    attempts: list = []
    checks: list = []
    dead_letters: list = []
    blocked: list = []
    guard_trips: list = []
    tamper_events: list = []
    kill_events: list = []  # HIGH J-001: PIPELINE_KILL observations
    quota_used: dict = {}
    # MEDIUM 2026-10-10: the work order's provider-call budget. None =
    # unbounded. Counted per dispatch_plan call in live mode (every
    # adapter.execute, including failed attempts — a call is a call).
    budget = plan.get("max_provider_calls")
    provider_calls_made = 0
    terminal: dict = {}       # ref -> check/marker dict (ordering gates)
    t3_results: dict = {}
    unit_texts: dict = {}       # unit_ref/bundle_id -> artifact text
    unit_artifact_refs: dict = {}  # unit_ref -> artifact file path
    t2_texts: dict = {}       # bundle_id -> (text, "pass"/"fail")
    attempts_made: dict = {}
    aborted = False
    # HIGH wave22 T4a structural (batch19-cycle54): mid-run tripwire
    # state -- one live-digest recheck at a run_id-seeded point.
    # MEDIUM wave24 (batch21-cycle60): the old (total_allocs+1)//2
    # midpoint was deterministic and observable -- any in-process code
    # counting dispatches knew exactly when the tripwire fired and
    # owned the entire second half. The point is now hash-derived
    # from run_id (microseconds + pid: unpredictable before the run),
    # uniform over [1, total_allocs].
    midrun_checked = False
    total_allocs = len(allocs)
    tripwire_point = _tripwire_point(run_id, total_allocs)

    def record_attempt(task_id, tier, n, record) -> dict:
        receipt = dict(record.receipt or {})
        entry = {
            "task_id": task_id,
            "tier": tier,
            "attempt": n,
            "terminal_state": record.terminal_state,
            "receipt_id": receipt.get("receipt_id", ""),
            "receipt_digest": _sha256_hex(_canonical_bytes(receipt)),
            "attempt_receipt": receipt,
            "failure_reason": receipt.get("failure_reason"),
        }
        attempts.append(entry)
        return entry

    def settle(ref: str, state: str, terminal_payload: dict) -> None:
        terminal[ref] = terminal_payload

    try:
        while remaining:
            # HIGH J-001 2026-10-10: the emergency brake. PIPELINE_KILL is
            # read at call time (flags.killed reads os.environ fresh), so a
            # kill set mid-run stops dispatch on the next loop iteration.
            # Everything not yet dispatched folds to aborted_by_kill; the
            # run seals with aborted=True and the kill event recorded.
            if flags.killed():
                kill_observed_at = _utc_iso()
                for a in remaining:
                    blocked.append({"task_id": a["task_id"],
                                    "tier": a.get("tier"),
                                    "reason": "aborted_by_kill"})
                    settle(_terminal_ref(a.get("tier"), a),
                           "aborted_by_kill",
                           {"terminal": "aborted_by_kill",
                            "reason": "PIPELINE_KILL observed mid-run"})
                n_killed = len(remaining)
                remaining.clear()
                aborted = True
                kill_events.append({
                    "observed_at": kill_observed_at,
                    "units_not_dispatched": n_killed,
                    "units_dispatched_before_kill": len(attempts),
                })
                break
            # HIGH wave22 T4a structural (batch19-cycle54): mid-run
            # tripwire -- re-verify the live-side digest against the
            # run-start snapshot once at the run_id-seeded point (not
            # the observable midpoint; MEDIUM wave24 batch21-cycle60).
            # Catches mid-run tampering that has not yet been restored;
            # a tamper->restore cycle fully inside one half still evades
            # (documented in `attests` and DRIVER.md).
            if (not midrun_checked and tripwire_point is not None
                    and len(attempts) >= tripwire_point):
                midrun_checked = True
                _midrun_object_tripwire(pipeline_code_ref)
            # schedule_order indexes inter-bundle deps from the allocations
            # it is given: pass the FULL batch (completed units stay in the
            # index via terminal), then filter to not-yet-run units.
            remaining_ids = {a["task_id"] for a in remaining}
            ready = [a for a in allocate.schedule_order(allocs, terminal)
                     if a["task_id"] in remaining_ids]
            if not ready:
                for a in remaining:
                    blocked.append({"task_id": a["task_id"],
                                    "tier": a.get("tier")})
                    settle(_terminal_ref(a.get("tier"), a), "blocked",
                           {"terminal": "blocked",
                            "reason": "upstream never terminal"})
                remaining.clear()
                break
            alloc = ready[0]
            remaining.remove(alloc)
            task_id = alloc["task_id"]
            tier = alloc["tier"]
            unit_ref = _terminal_ref(tier, alloc)

            # MED 2026-10-10: deterministic units skip the provider
            # adapter entirely — the operator-authored artifact file is
            # read locally (zero provider calls, zero quota, zero budget
            # spend). Live mode only; shadow keeps its hermetic fake.
            det_adapter = None
            if mode == "live" and tier == 3:
                _asg = alloc.get("assignment") or {}
                if _asg.get("deterministic"):
                    _asg_inputs = _asg.get("inputs") or {}
                    det_adapter = _DeterministicFileAdapter(
                        _asg.get("artifact_file"),
                        goal_text=(f"{_asg_inputs.get('title') or ''}\n"
                                   f"{_asg_inputs.get('body') or ''}"),
                        code_ref_digest=_import_time_tree_sha256())

            # Inner retry loop: runs until the unit is terminal or is
            # requeued at the tail for another attempt.
            if tier == 1:
                # HIGH track-h T1 grounding: the T1 envelope carries the
                # actual T3 artifact texts, not just receipt digests.
                # The final tier must see the evidence it is supposed to
                # integrate -- without it, T1 fabricates (7 cycles, 0
                # proper summaries) or refuses for lack of evidence.
                _asg = alloc.get("assignment") or {}
                _scope = _asg.get("context_scope")
                if isinstance(_scope, dict):
                    _scope["t3_artifact_texts"] = {
                        ref: text for ref, text in unit_texts.items()}
            while True:
                n = attempts_made.get(task_id, 0) + 1
                attempt_id = f"{run_id}-a{n}"
                # MEDIUM 2026-10-10: enforce the work order's
                # provider-call budget BEFORE reserving or spending. When
                # exhausted, this unit and everything still queued are
                # blocked with a named reason — the driver never exceeds
                # the WO contract (live mode only; shadow spends nothing).
                # MEDIUM J-018: strict pre-dispatch accounting. A composite
                # adapter declares max_invocations_per_execute (default 1);
                # the dispatch is refused when even the declared minimum
                # would breach the budget. The true self-reported count is
                # added post-dispatch (below), so the worst case is one
                # dispatch's overshoot, never silent non-compliance.
                if det_adapter is not None:
                    _upcoming = 0  # deterministic units spend nothing
                else:
                    _upcoming = getattr(adapter, "max_invocations_per_execute", 1)
                    if (isinstance(_upcoming, bool)
                            or not isinstance(_upcoming, int) or _upcoming < 1):
                        _upcoming = 1
                if (mode == "live" and budget is not None
                        and provider_calls_made + _upcoming > budget):
                    why = ("provider-call budget exhausted "
                           f"({provider_calls_made}/{budget})")
                    for a in [alloc] + remaining:
                        blocked.append({"task_id": a["task_id"],
                                        "tier": a.get("tier"),
                                        "reason": why})
                        settle(_terminal_ref(a.get("tier"), a),
                               "blocked",
                               {"terminal": "blocked", "reason": why})
                    remaining.clear()
                    break
                resv_id = None
                if det_adapter is None:
                    try:
                        # Red-team 8E: the guard must see the effective provider
                        # (CLI override wins, else the adapter's own identity) so
                        # the pool matches the actual provider -- never silently
                        # spend another provider's quota.
                        eff_provider = (args.provider
                                        or getattr(adapter, "provider_id", None))
                        g = quota_guard.reserve_for_dispatch(
                            task_id, tier, attempt_id, provider=eff_provider)
                    except (allocate.AllocatorError, KeyError) as exc:
                        raise _GuardAbort(
                            {"message": f"quota guard: no pool for tier {tier} "
                                        f"({exc})",
                             "reason_code": "NO_POOL"}) from exc
                    if "paused" in g:
                        raise _GuardAbort(g["paused"])
                    if "refusal" in g:
                        raise _GuardAbort(
                            {"message": f"quota guard refused dispatch of "
                                        f"{task_id}: "
                                        f"{g['refusal'].get('reason_code')}",
                             "reason_code": g["refusal"].get("reason_code"),
                             "refusal": g["refusal"]})
                    reservation = g["reservation"]
                    resv_id = reservation["reservation_id"]
                # else: deterministic unit — no provider spend, no reservation.

                try:
                    # C16-001: thread the driver's 1-based attempt counter
                    # into dispatch_plan as a 0-based attempt index, so a
                    # retry lands on a distinct artifact path and every
                    # sealed receipt keeps matching its own file bytes
                    # (without this, the retry overwrites attempt 1's
                    # artifact and invalidates its receipt).
                    records = driver_dispatch.dispatch_plan(
                        [alloc], None,
                        det_adapter if det_adapter is not None else adapter,
                        run_dir, mode=mode,
                        t3_results=t3_results,
                        attempt_index_map={task_id: n - 1},
                        timeout_seconds=getattr(args, "timeout_secs", None),
                        dispatch_client=dispatch_client,
                        run_nonce=run_id)
                    record = records[0]
                except driver_dispatch.KillObserved as exc:
                    # HIGH J-001: kill landed between the loop-top check
                    # and dispatch. Same abort path as the loop-top kill.
                    not_dispatched = [alloc] + remaining
                    for a in not_dispatched:
                        blocked.append({"task_id": a["task_id"],
                                        "tier": a.get("tier"),
                                        "reason": "aborted_by_kill"})
                        settle(_terminal_ref(a.get("tier"), a),
                               "aborted_by_kill",
                               {"terminal": "aborted_by_kill",
                                "reason": f"PIPELINE_KILL: {exc}"})
                    remaining.clear()
                    aborted = True
                    kill_events.append({
                        "observed_at": _utc_iso(),
                        "units_not_dispatched": len(not_dispatched),
                        "units_dispatched_before_kill": len(attempts),
                        "at": "dispatch_plan entry",
                    })
                    break
                except driver_dispatch.DispatchError as exc:
                    if resv_id is not None:
                        quota_guard.release(resv_id)
                    outcome = retry_loop.handle_failure(
                        task_id, tier, "PERMANENT", n,
                        deps.get(task_id, ()),
                        reason=f"dispatch_error: {exc}")
                else:
                    if mode == "live" and det_adapter is None:
                        # MEDIUM J-018 2026-10-10: count TRUE provider
                        # invocations, not dispatches. A composite adapter
                        # making 3 internal calls per execute() reports
                        # provider_invocations=3 on its attempt record;
                        # the WO author's "at most N provider calls" budget
                        # is enforced against that sum. The count is
                        # adapter-reported (validated positive-int in
                        # worker.run_unit); the driver cannot independently
                        # verify it -- documented boundary, not closed.
                        # Deterministic units spend nothing.
                        provider_calls_made += record.provider_invocations
                    attempts_made[task_id] = n
                    entry = record_attempt(task_id, tier, n, record)
                    if record.terminal_state == "completed":
                        if resv_id is not None:
                            quota_guard.reconcile(resv_id, 1)
                            quota_used[alloc["provider"]] = (
                                quota_used.get(alloc["provider"], 0) + 1)
                        tamper_reason = None
                        try:
                            text = _read_unit_artifact(record.artifact_ref)
                        except ArtifactNotRegular as exc:
                            # Tamper evidence: fail the attempt (retryable
                            # at tail -> dead letter with a sealed receipt),
                            # never hang on a FIFO or ingest foreign content.
                            # The retry-loop reason is dropped on retry, so
                            # the event is also sealed into the run receipt.
                            tamper_reason = f"artifact_not_regular: {exc}"
                            tamper_events.append({
                                "task_id": task_id, "tier": tier,
                                "attempt": n, "reason": tamper_reason,
                                "artifact_ref": record.artifact_ref,
                                "at": _utc_iso(),
                            })
                        except OSError:
                            text = ""
                        if tamper_reason is not None:
                            outcome = retry_loop.handle_failure(
                                task_id, tier, "VERIFICATION_FAILURE", n,
                                deps.get(task_id, ()),
                                reason=tamper_reason)
                        else:
                            unit_texts[unit_ref] = text
                            unit_artifact_refs[unit_ref] = record.artifact_ref
                            try:
                                check_unit, check_art = _check_unit_shapes(
                                    tier, alloc, plan, unit_texts, t2_texts,
                                    terminal)
                                check = driver_guards.run_tier_check(
                                    tier, check_unit, check_art)
                            except Exception as exc:  # check itself broke
                                outcome = retry_loop.handle_failure(
                                    task_id, tier, "VERIFICATION_FAILURE", n,
                                    deps.get(task_id, ()),
                                    reason=f"check_error: "
                                           f"{type(exc).__name__}: {exc}")
                            else:
                                outcome = retry_loop.handle_check(
                                    task_id, tier, n, check,
                                    deps.get(task_id, ()))
                    else:
                        if resv_id is not None:
                            quota_guard.release(resv_id)
                        outcome = retry_loop.handle_failure(
                            task_id, tier, _failure_class_for(record), n,
                            deps.get(task_id, ()),
                            reason=entry["failure_reason"] or
                            record.terminal_state)

                action = outcome["action"]
                if action == "retry_at_tail":
                    # HIGH J-002: the retry policy computed a backoff and
                    # the driver used to ignore it (0.104s vs mandated
                    # 30s), hot-looping rate-limited providers into 429s.
                    # Honor it before requeueing.
                    # MEDIUM J-001-residual (wave7 2026-10-10): the brake
                    # was loop-top only, so a kill set during the backoff
                    # waited out the full window (29.02s measured). Sleep
                    # in 1s increments re-reading the flag; cut short on
                    # kill. The unit is still requeued and the loop-top
                    # check aborts it as aborted_by_kill next iteration.
                    backoff_s = outcome.get("backoff_s") or 0
                    if backoff_s > 0:
                        _sleep_kill_aware(_sleep, backoff_s)
                    remaining.append(alloc)  # tail, never head-of-line
                    break
                if action == "ok":
                    check = outcome["check"]
                    checks.append({
                        "task_id": task_id, "tier": tier,
                        "op": check.get("op", ""),
                        "outcome": ("pass" if check.get("pass") is True
                                    else "fail" if check.get("pass") is False
                                    else "unknown"),
                        "evidence_refs": list(check.get("evidence_refs", [])),
                        "measured": dict(check.get("measured", {})),
                    })
                    settle(unit_ref, "completed",
                           {"check": check})
                    if tier == 3:
                        t3_results[unit_ref] = {
                            "artifact_ref": record.artifact_ref,
                            "receipt": record.receipt,
                        }
                    if tier == 2:
                        t2_texts[unit_ref] = (
                            "\n".join(
                                unit_texts.get(uid, "")
                                for uid in check_unit.get("item_ids", [])
                            ),
                            "pass" if outcome["check"].get("pass") is True
                            else "fail",
                        )
                        # The T1 kit's evidence accumulates as T2s complete:
                        # schedule_order only admits T1 with non-empty
                        # evidence_refs, and the T2 receipt digests ARE the
                        # run's evidence. The kit scope is shared (shallow
                        # copy) with the T1 allocation's assignment, so the
                        # envelope built at T1 dispatch time carries it.
                        kit_scope = (plan["kit_raw"].get("context_scope")
                                     or {})
                        kit_scope.setdefault("evidence_refs", []).append(
                            entry["receipt_digest"])
                    break
                if action == "warn":
                    # Adoption sprint 2026-10-10 (check severities): a
                    # warn-severity check failed. Seal the honest verdict,
                    # record it in the falsification log, and CONTINUE --
                    # no dead-letter, dependents proceed. The artifact
                    # flows downstream like a pass, but the sealed entry
                    # says outcome="warn" so no consumer mistakes it for
                    # a clean pass.
                    check = outcome["check"]
                    checks.append({
                        "task_id": task_id, "tier": tier,
                        "op": check.get("op", ""),
                        "outcome": "warn",
                        "severity": "warn",
                        "evidence_refs": list(check.get("evidence_refs", [])),
                        "measured": dict(check.get("measured", {})),
                    })
                    _record_check_warning(task_id, tier, check, run_id)
                    settle(unit_ref, "completed",
                           {"check": check, "warned": True})
                    if tier == 3:
                        t3_results[unit_ref] = {
                            "artifact_ref": record.artifact_ref,
                            "receipt": record.receipt,
                        }
                    if tier == 2:
                        t2_texts[unit_ref] = (
                            "\n".join(
                                unit_texts.get(uid, "")
                                for uid in check_unit.get("item_ids", [])
                            ),
                            # Failed check: keeps the "fail" label for the
                            # T1 evidence gate (line ~1631 checks =="pass").
                            # The warn is recorded in the sealed entry above.
                            "fail",
                        )
                    break
                if action != "ok" and outcome.get("check") is not None:
                    # A check ran and its verdict failed (or was unknown):
                    # seal the honest verdict even though the task is now
                    # dead-lettered/blocked/failed. Without this, a failed
                    # T1 gate evaporates into a bare "blocked" with no
                    # record of what it actually verified.
                    check = outcome["check"]
                    checks.append({
                        "task_id": task_id, "tier": tier,
                        "op": check.get("op", ""),
                        "outcome": ("pass" if check.get("pass") is True
                                    else "fail" if check.get("pass") is False
                                    else "unknown"),
                        "evidence_refs": list(check.get("evidence_refs", [])),
                        "measured": dict(check.get("measured", {})),
                        "terminal_action": action,
                    })
                if action == "dead_letter":
                    dl_receipt = outcome["receipt"]
                    dead_letters.append({
                        "task_id": task_id, "tier": tier,
                        "receipt": dl_receipt,
                    })
                    settle(unit_ref, "dead_letter",
                           {"terminal": "dead_letter",
                            "receipt": dl_receipt})
                    break
                if action == "blocked":
                    blocked.append({"task_id": task_id, "tier": tier})
                    settle(unit_ref, "blocked",
                           {"terminal": "blocked",
                            "reason": "retry policy blocked"})
                    for dep in outcome.get("blocked_dependents", []):
                        dep_alloc = next(
                            (a for a in remaining
                             if a["task_id"] == dep), None)
                        if dep_alloc is None:
                            continue
                        remaining.remove(dep_alloc)
                        blocked.append({"task_id": dep,
                                        "tier": dep_alloc.get("tier")})
                        settle(_terminal_ref(dep_alloc.get("tier"),
                                                  dep_alloc),
                               "blocked",
                               {"terminal": "blocked",
                                "reason": f"blocked by {task_id}"})
                    break
                # action == "failed"
                settle(unit_ref, "failed",
                       {"terminal": "failed",
                        "reason": outcome.get("reason", "failed")})
                break
    except _GuardAbort as exc:
        aborted = True
        guard_trips.append(exc.record)
        # never-dispatched units stay unrun (kept, not blocked)
    except Exception as exc:  # never leak a traceback as the report
        print(f"error: run aborted ({type(exc).__name__}: {exc})",
              file=sys.stderr)
        return EXIT_RUN_FAILED

    finished_at = _utc_iso()
    wall = time.monotonic() - t0
    # MEDIUM track-b R2b: cross-goal interface agreement over completed
    # T3 artifacts, sealed in the receipt as deterministic evidence.
    composition = _check_composition([
        {"unit_ref": ref, "content": text}
        for ref, text in unit_texts.items()])
    # MEDIUM wave10 composition-gate (batch 7, cycle 20): a failed
    # composition fails the run -- see the receipt comment at
    # "composition_failed". The broken app is not shippable.
    composition_failed = (composition or {}).get("verdict") == "fail"
    # MEDIUM wave20 sys.modules pre-seeding (batch17-cycle48): re-bind
    # the live module objects at SEAL time -- _pipeline_code_ref ran at
    # run start, and in-memory tampering during the run would otherwise
    # seal undetected. Non-empty object drift fails the run exactly
    # like disk drift.
    _refresh_seal_time_audit(pipeline_code_ref)
    # MEDIUM wave16 code_ref_drift (batch 13, cycle 38): non-empty drift
    # fails the run -- the code that sealed this receipt differs from the
    # code that was imported. Same treatment as the composition gate:
    # sealed at receipt top level, surfaced in report.json, non-zero
    # exit, materialization blocked. code_ref_drift None = honest
    # unknown (different tree), not drift -- only a non-empty list fails.
    code_ref_drifted = bool((pipeline_code_ref or {}).get("code_ref_drift"))
    # MEDIUM wave20 sys.modules pre-seeding (batch17-cycle48): live
    # module-object drift fails the run exactly like disk drift -- the
    # executed code differs from the attested bytes. One gate, existing
    # machinery; the itemized lists stay separate for diagnosis.
    code_ref_drifted = code_ref_drifted or bool(
        (pipeline_code_ref or {}).get("module_object_drift"))
    # HIGH wave22 T4a structural (batch19-cycle54): the mid-run
    # tripwire joins the same gate -- un-restored mid-run tampering
    # fails the run.
    code_ref_drifted = code_ref_drifted or bool(
        (pipeline_code_ref or {}).get("midrun_object_drift"))
    # LOW rpm-state staleness (wave13 2026-10-10): the token bucket is
    # live -- seal the end-of-run hash alongside the start hash so the
    # receipt does not attest a state that no longer holds.
    pipeline_code_ref["gemini_rpm_state_sha256_at_end"] = \
        _rpm_state_sha256()
    receipt = _build_run_receipt(
        run_id=run_id, work_order_id=plan["work_order_id"],
        work_order_sha256=wo_sha, mode=mode, provider=args.provider,
        plan=plan, attempts=attempts, checks=checks,
        dead_letters=dead_letters, blocked=blocked,
        guard_trips=guard_trips, tamper_events=tamper_events,
        kill_events=kill_events, composition=composition,
        composition_failed=composition_failed,
        code_ref_drifted=code_ref_drifted,
        quota_used=quota_used,
        provider_call_budget=budget, provider_calls_made=provider_calls_made,
        pipeline_code_ref=pipeline_code_ref,
        started_at=started_at, finished_at=finished_at,
        wall_seconds=wall, aborted=aborted)
    report = _build_report(receipt, run_dir)
    # MEDIUM track-h: sanctioned materialize step. Aborted runs never
    # materialize (a partial app is worse than none). The summary is
    # sealed in the receipt so the copy step is logged, not hand-done.
    # MEDIUM wave6 composition re-attack (batch 5, cycle 15): a failed
    # composition verdict was advisory-only and the non-composing app
    # still materialized as delivered. Composition "fail" now gates
    # materialization too -- a broken composition is worse than none,
    # same rationale as aborted runs.
    materialized: dict = {"target": None, "copied": [],
                          "skipped": "run aborted or no materialize dir"}
    if (composition or {}).get("verdict") == "fail":
        materialized["skipped"] = "composition check failed"
    elif code_ref_drifted:
        materialized["skipped"] = "code ref drift detected"
    elif not aborted and (args.materialize_dir or
                          plan.get("materialize_dir")):
        try:
            materialized = _materialize(run_dir, plan, args, unit_texts,
                                        unit_artifact_refs)
        except RunDirError as exc:
            print(f"error: materialize refused: {exc}", file=sys.stderr)
            return EXIT_RUN_FAILED
    receipt["materialized"] = materialized
    try:
        _write_run_files(run_dir, receipt, report)
    except RunDirError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return EXIT_RUN_FAILED
    # Run sealed: release our run-dir claim (cycle 40 run isolation).
    _release_run_claim(run_dir)
    print(format_report(report))
    if composition_failed:
        drift = (composition or {}).get("drift") or []
        print(f"error: composition check failed "
              f"({len(drift)} drifted file(s)); run sealed as failed, "
              f"nothing materialized", file=sys.stderr)
    if code_ref_drifted:
        cdrift = (pipeline_code_ref or {}).get("code_ref_drift") or []
        modrift = (pipeline_code_ref or {}).get("module_object_drift") or []
        print(f"error: code ref drift detected (disk: {cdrift}; "
              f"live-objects: {modrift}); run sealed as failed, "
              f"nothing materialized",
              file=sys.stderr)
    return EXIT_RUN_FAILED if (aborted or composition_failed
                               or code_ref_drifted) else EXIT_OK


# ---------------------------------------------------------------------------
# Dry-run path (Goal 2) — now also writes the sealed receipt + report
# ---------------------------------------------------------------------------

def run_dry_run(args: argparse.Namespace, wo_path: Path,
                wo_bytes: bytes) -> int:
    wo_sha = hashlib.sha256(wo_bytes).hexdigest()
    run_id = make_run_id(wo_sha)
    try:
        wo_text = wo_bytes.decode("utf-8")
    except UnicodeDecodeError:
        print("error: work-order file is not valid UTF-8", file=sys.stderr)
        return EXIT_RUN_FAILED
    try:
        plan = plan_dry_run(wo_text, wo_sha, run_id,
                            provider=args.provider)
    except Exception as exc:  # never leak a traceback as the plan
        print(f"error: dry-run planning failed "
              f"({type(exc).__name__}: {exc})", file=sys.stderr)
        return EXIT_RUN_FAILED
    if not plan.get("ok"):
        print("error: malformed work order:", file=sys.stderr)
        for err in plan.get("errors", []):
            print(f"  - {err}", file=sys.stderr)
        return EXIT_RUN_FAILED
    print(format_plan(plan))

    try:
        run_dir = _open_run_dir(args.run_dir, run_id, wo_sha,
                            force=getattr(args, 'force_run_dir', False))
    except RunDirError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return EXIT_RUN_FAILED
    started_at = _utc_iso()
    pipeline_code_ref = _pipeline_code_ref(adapter=args.adapter,
                                           provider=args.provider)
    # HIGH wave22 T4b (batch19-cycle52): run_dry_run never refreshed the
    # seal-time object audit -- _pipeline_code_ref runs at dry-run start,
    # so in-memory tampering DURING the dry run sealed clean with no
    # restore needed. Mirror run_exec: re-bind the live module objects
    # just before the drift gate.
    _refresh_seal_time_audit(pipeline_code_ref)
    # MEDIUM wave18 dry-run drift dishonesty (batch15-cycle44): the
    # dry-run receipt sealed top-level code_ref_drifted:false (the
    # _build_run_receipt default) while the sealed pipeline_code_ref
    # detail listed real drift -- an internally contradictory sealed
    # attestation, obtainable with zero provider calls. Dry-run now
    # evaluates drift exactly like run_exec and applies the same gate:
    # non-empty drift fails the run, surfaces in the receipt/report,
    # and blocks materialization (dry-run never materializes anyway).
    # MEDIUM wave20 (batch17-cycle48): live module-object drift joins
    # the same gate -- a pre-seeded sys.modules must fail dry-run too.
    code_ref_drifted = bool((pipeline_code_ref or {}).get("code_ref_drift"))
    code_ref_drifted = code_ref_drifted or bool(
        (pipeline_code_ref or {}).get("module_object_drift"))
    receipt = _build_run_receipt(
        run_id=run_id, work_order_id=plan["work_order_id"],
        work_order_sha256=wo_sha, mode="dry-run", provider=args.provider,
        plan=plan, attempts=[], checks=[], dead_letters=[], blocked=[],
        guard_trips=[], quota_used={}, started_at=started_at,
        code_ref_drifted=code_ref_drifted,
        pipeline_code_ref=pipeline_code_ref,
        finished_at=_utc_iso(), wall_seconds=0.0, aborted=False)
    report = _build_report(receipt, run_dir)
    try:
        _write_run_files(run_dir, receipt, report)
    except RunDirError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return EXIT_RUN_FAILED
    # Run sealed: release our run-dir claim (cycle 40 run isolation).
    _release_run_claim(run_dir)
    print(f"run receipt: {run_dir}/run-receipt.json (sealed)")
    print(f"report: {run_dir}/report.json")
    if code_ref_drifted:
        cdrift = (pipeline_code_ref or {}).get("code_ref_drift") or []
        modrift = (pipeline_code_ref or {}).get("module_object_drift") or []
        print(f"error: code ref drift detected (disk: {cdrift}; "
              f"live-objects: {modrift}); dry-run sealed as failed",
              file=sys.stderr)
        return EXIT_RUN_FAILED
    return EXIT_OK


# ---------------------------------------------------------------------------
# main (Goal 1)
# ---------------------------------------------------------------------------

def main(argv=None) -> int:
    args = parse_args(argv)  # usage errors exit 2 inside argparse
    wo_path = Path(args.work_order)
    if not wo_path.is_file():
        print(f"error: work-order file not found: {wo_path}", file=sys.stderr)
        return EXIT_RUN_FAILED
    try:
        wo_bytes = wo_path.read_bytes()
    except OSError as exc:
        print(f"error: cannot read work-order file: {exc}", file=sys.stderr)
        return EXIT_RUN_FAILED

    mode = mode_of(args)
    # C13-002: --adapter is silently ignored outside --live (shadow pins
    # its own FakeAdapter; dry-run never dispatches). Fail closed instead
    # of letting a user believe their adapter is in play.
    if args.adapter and mode != "live":
        return _fail_usage("--adapter only applies to --live")
    if mode == "dry-run":
        return run_dry_run(args, wo_path, wo_bytes)
    if mode == "live":
        try:
            adapter = _load_cli_adapter(args.adapter)
        except AdapterSpecError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return EXIT_RUN_FAILED
        return run_exec(args, mode, wo_path, wo_bytes, adapter=adapter)
    # shadow: fake adapter inside dispatch_plan
    return run_exec(args, mode, wo_path, wo_bytes, adapter=None)


def _load_cli_adapter(spec):
    """Load a --live adapter from a 'dotted.module:ClassName' spec.

    Deterministic import + instantiation; every failure is a plain error
    (never a silent downgrade). The class must expose a callable
    ``execute(envelope) -> dict`` and be instantiable with no arguments.
    BaseException from instantiation (e.g. SystemExit from ``sys:exit``)
    is converted to AdapterSpecError: the CLI boundary is fail-closed,
    never a raw process exit.
    """
    if not spec:
        return None  # run_exec raises the plain --live adapter error
    if not isinstance(spec, str) or spec.count(":") != 1:
        raise AdapterSpecError(
            f"--adapter must be 'dotted.module:ClassName', got {spec!r}")
    mod_name, cls_name = spec.split(":", 1)
    if not mod_name or not cls_name:
        raise AdapterSpecError(
            f"--adapter must be 'dotted.module:ClassName', got {spec!r}")
    try:
        module = importlib.import_module(mod_name)
    except Exception as exc:
        raise AdapterSpecError(
            f"--adapter: cannot import module {mod_name!r}: {exc}") from exc
    try:
        cls = getattr(module, cls_name)
    except AttributeError:
        raise AdapterSpecError(
            f"--adapter: module {mod_name!r} has no class {cls_name!r}")
    if not callable(cls):
        raise AdapterSpecError(
            f"--adapter: {mod_name}:{cls_name} is not callable")
    try:
        adapter = cls()
    except BaseException as exc:
        raise AdapterSpecError(
            f"--adapter: cannot instantiate {mod_name}:{cls_name} "
            f"with no arguments: {type(exc).__name__}: {exc}") from exc
    if not callable(getattr(adapter, "execute", None)):
        raise AdapterSpecError(
            f"--adapter: {mod_name}:{cls_name} has no callable "
            f"execute(envelope) method")
    return adapter


class AdapterSpecError(Exception):
    """Plain error for a bad --adapter spec (usage-level, exit 1)."""


class _DeterministicError(Exception):
    """A deterministic unit's artifact contract is broken (missing file,
    outside the working directory, symlink, unreadable, empty). The
    driver classifies this PERMANENT: retrying cannot fix the contract."""


def _resolve_deterministic_artifact(raw: object) -> Path:
    """Resolve a deterministic unit's Artifact-File path, fail-closed.

    Relative paths resolve against the driver's cwd; the resolved path
    must stay inside the cwd (mirrors the --run-dir containment rule),
    must not be a symlink, and must be a regular file. Anything else is
    a _DeterministicError — a broken work-order contract, never retried
    as if it might clear.
    """
    if not isinstance(raw, str) or not raw:
        raise _DeterministicError(
            "deterministic unit has no artifact_file")
    p = Path(raw)
    if not p.is_absolute():
        p = Path.cwd() / p
    if p.is_symlink():
        raise _DeterministicError(
            f"deterministic artifact_file is a symlink: {raw!r} (refusing)")
    try:
        resolved = p.resolve()
    except (OSError, ValueError) as exc:
        raise _DeterministicError(
            f"deterministic artifact_file unresolvable: {exc}") from exc
    try:
        root = Path.cwd().resolve()
    except (OSError, ValueError) as exc:
        raise _DeterministicError(
            f"deterministic artifact_file: cwd unresolvable: {exc}") from exc
    if resolved != root and root not in resolved.parents:
        raise _DeterministicError(
            f"deterministic artifact_file outside working directory: "
            f"{raw!r} (refusing)")
    if not resolved.is_file():
        raise _DeterministicError(
            f"deterministic artifact_file is not a regular file: {raw!r}")
    return resolved


def _record_check_warning(task_id: str, tier: int, check: dict,
                          run_id: str) -> None:
    """Record a warn-severity check failure in the falsification log.

    Best-effort: the verdict is already sealed in the run receipt (the
    durable record); this is the secondary index. An OSError here must
    not fail the run -- the warn already decided to continue.
    """
    try:
        log_path = Path(__file__).resolve().parent.parent / "falsification.jsonl"
        falsification.append(log_path, {
            "claim_id": f"check-warn/{task_id}",
            "severity": "LOW",
            "kind": "check-warning",
            "summary": (f"warn-severity check failed without dead-lettering: "
                        f"op={check.get('op', '')}"),
            "evidence": [f"run_id={run_id}", f"tier={tier}"],
            "check": {k: check.get(k) for k in
                      ("op", "pass", "severity", "evidence_refs", "measured")
                      if k in check},
        })
    except OSError:
        pass


def _record_plan_warning(run_id: str, warning: str) -> None:
    """Record a plan-time warn annotation in the falsification log.

    Best-effort, same contract as _record_check_warning: the plan
    result carries the warnings (the durable record); this is the
    secondary index.
    """
    try:
        log_path = Path(__file__).resolve().parent.parent / "falsification.jsonl"
        falsification.append(log_path, {
            "claim_id": "plan-warn/mixed-script",
            "severity": "LOW",
            "kind": "plan-warning",
            "summary": warning,
            "evidence": [f"run_id={run_id}"],
        })
    except OSError:
        pass


def _import_time_tree_sha256() -> str:
    """Tree sha of the import-time code snapshot, for cache keys.

    Same construction as the seal-time import_tree_sha256 (sha256 over
    (rel, digest) pairs), but over the snapshot's own digest dict in
    sorted order -- stable within a process, and any tree change alters
    the key. Empty string when the snapshot is unavailable (tests): the
    cache key still binds goal + artifact content, it just doesn't
    distinguish code versions.
    """
    snap = _IMPORT_TIME_DIGESTS
    if not snap or not snap.get("digests"):
        return ""
    ih = hashlib.sha256()
    for rel in sorted(snap["digests"]):
        ih.update(rel.encode("utf-8"))
        ih.update(b"\x00")
        ih.update(str(snap["digests"][rel]).encode("utf-8"))
        ih.update(b"\x00")
    return ih.hexdigest()


class _DeterministicFileAdapter:
    """Local adapter for deterministic units: zero provider calls.

    Reads the operator-authored artifact file fresh on every execute();
    the bytes are sealed into the attempt receipt, so what ran is what
    is recorded. Failures raise _DeterministicError (PERMANENT).

    Adoption sprint 2026-10-10: content-addressed cache (cf. Bazel
    action cache). The cache key binds (goal text, artifact relpath,
    code-ref tree digest, artifact content sha256): identical inputs
    seal from cache (cache_hit=True in the result); a changed artifact
    file is a different key, so stale bytes can never be served.
    """
    provider_id = "deterministic"

    def __init__(self, artifact_file: object, *,
                 goal_text: str = "",
                 code_ref_digest: str = "") -> None:
        self._artifact_file = artifact_file
        self._goal_text = goal_text or ""
        self._code_ref_digest = code_ref_digest or ""

    def execute(self, envelope: dict) -> dict:
        path = _resolve_deterministic_artifact(self._artifact_file)
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, ValueError, UnicodeError) as exc:
            raise _DeterministicError(
                f"deterministic artifact_file unreadable: {exc}") from exc
        if not text:
            raise _DeterministicError(
                "deterministic artifact_file is empty")
        content_sha = hashlib.sha256(text.encode("utf-8")).hexdigest()
        key = artifact_cache.cache_key(
            self._goal_text, str(self._artifact_file),
            f"{self._code_ref_digest}:{content_sha}")
        cached = artifact_cache.lookup(key)
        if cached is not None:
            cached_text = cached.decode("utf-8", errors="strict")
            return {
                "artifact_text": cached_text,
                "response": {"summary": "deterministic local artifact; "
                                        "no provider used; cache hit"},
                "elapsed_seconds": 0.0,
                "cache_hit": True,
            }
        artifact_cache.store(key, text.encode("utf-8"),
                             {"artifact_file": str(self._artifact_file)})
        return {
            "artifact_text": text,
            "response": {"summary": "deterministic local artifact; "
                                    "no provider used"},
            "elapsed_seconds": 0.0,
            "cache_hit": False,
        }


class RunDirError(Exception):
    """Plain error for an unusable --run-dir (usage-level, exit 1)."""


class ArtifactNotRegular(Exception):
    """A completed unit's artifact was not a regular file at read time
    (C13-001). The worker always writes a regular file; a symlink, FIFO,
    socket or device here means the run dir was modified post-write
    (e.g. a hostile in-process adapter's helper thread)."""


def _read_unit_artifact(artifact_ref: str) -> str:
    """Read one completed unit's artifact text, fail-closed.

    Never read_text() a non-regular file: a FIFO would block the read
    forever (whole-run DoS), a symlink would launder foreign content
    into the tier checks and sealed receipts. A missing/unreadable
    regular file still raises OSError (caller maps to empty text).
    """
    p = Path(artifact_ref)
    # Mirror the C12-001 pattern: a symlink is never followed; a missing
    # path still raises OSError below (caller's empty-text path); only an
    # existing non-regular file is tamper evidence.
    if p.is_symlink() or (p.exists() and not p.is_file()):
        raise ArtifactNotRegular(
            f"refusing non-regular artifact: {artifact_ref!r}")
    return p.read_text(encoding="utf-8")


def _open_run_dir(run_dir_arg, run_id, wo_sha, force: bool = False) -> Path:
    """Resolve + validate the run directory, fail-closed.

    Containment rule: the run dir is honored EXACTLY AS SPELLED
    (lexically normalized; relative or absolute). A relative path
    whose ``..`` segments escape the current directory is refused --
    pass an absolute path for locations elsewhere. Any symlink in the
    resolution chain of an existing component is refused outright --
    a symlink is a hidden redirection, and the driver never follows
    one out (or in).

    Also fail-closed: an existing non-directory at the path, an
    OSError at creation, a non-writable dir, symlinks planted inside
    an existing run dir, and a foreign run-receipt.json. Only a
    receipt from the SAME work order (matching work_order_sha256)
    may be overwritten -- i.e. a re-run -- never a silent clobber
    of another run's artifacts.

    HIGH J-011 2026-10-10: a SEALED run receipt (a finished run's
    record) is history and is never overwritten, even by a re-run of
    the same work order -- a second run pointed at the same dir would
    silently destroy the sealed record with no warning (demonstrated:
    hostile run replaced a legitimate run's receipt + artifacts and
    the forgery verified clean). Refuse unless force=True
    (--force-run-dir: explicit operator intent to rewrite history).
    """
    raw = Path(run_dir_arg) if run_dir_arg else Path("runs") / run_id
    root = Path(os.path.abspath(os.getcwd()))
    lexical = Path(os.path.abspath(str(raw)))
    if lexical != root and root not in lexical.parents:
        raise RunDirError(
            f"--run-dir must resolve inside the current working "
            f"directory, got {raw}")
    resolved = raw.resolve()
    if resolved != lexical:
        raise RunDirError(
            f"--run-dir resolves through a symlink: {raw} -> {resolved}; "
            f"refusing (pass the real path)")
    if resolved.exists() and not resolved.is_dir():
        raise RunDirError(f"--run-dir exists and is not a directory: "
                          f"{resolved}")
    try:
        resolved.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        raise RunDirError(
            f"--run-dir cannot be created: {resolved} "
            f"({type(exc).__name__}: {exc})") from exc
    if not os.access(resolved, os.W_OK | os.X_OK):
        raise RunDirError(f"--run-dir is not writable: {resolved}")
    for child in resolved.iterdir():
        if child.is_symlink():
            raise RunDirError(
                f"--run-dir contains a planted symlink: {child.name}; "
                f"refusing")
        # MEDIUM wave19 (batch 16, cycle 45): the symlink-only scan let
        # FIFOs/sockets/devices through, and a FIFO planted as
        # .run-claim.json hung the driver forever in a blocking
        # read_text() (fail-deadly, not fail-closed). Refuse any special
        # file outright. Directories are still allowed (harmless).
        if not child.is_dir() and not child.is_file():
            raise RunDirError(
                f"--run-dir contains a planted non-regular special file: "
                f"{child.name}; refusing")
    receipt = resolved / "run-receipt.json"
    # C12-001: never read_text() a non-regular file. A FIFO/socket/device
    # planted as run-receipt.json would block the read forever (DoS);
    # the pre-existing symlink scan above misses non-symlink specials.
    if receipt.is_symlink() or receipt.exists():
        if receipt.is_symlink() or not receipt.is_file():
            raise RunDirError(
                f"--run-dir holds a non-regular run-receipt.json; "
                f"refusing: {resolved}")
        try:
            prior = json.loads(receipt.read_text(encoding="utf-8"))
        except (OSError, ValueError, RecursionError):
            # RecursionError: hostile 100k-deep nesting in a planted
            # run-receipt.json (C17-001) -- unparseable, therefore foreign.
            prior = None
        if (not isinstance(prior, dict)
                or prior.get("work_order_sha256") != wo_sha):
            raise RunDirError(
                f"--run-dir holds a foreign run-receipt.json; refusing "
                f"to clobber: {resolved}")
        # HIGH J-011: a sealed receipt is a finished run's immutable
        # record. Never overwrite it silently -- not even for a re-run
        # of the same work order. --force-run-dir overrides explicitly.
        seal = prior.get("seal") if isinstance(prior, dict) else None
        if (isinstance(seal, dict) and seal.get("chain_head")
                and not force):
            raise RunDirError(
                f"--run-dir holds a SEALED run-receipt.json (run "
                f"{prior.get('run_id', '?')}); refusing to overwrite "
                f"history: {resolved} (use --force-run-dir to rewrite it)")
    # HIGH 2026-10-10 (run isolation, cycle 40): the checks above are
    # TOCTOU -- two concurrent drivers pointed at the same (empty or
    # unsealed) dir both pass them, then interleave writes (track-a
    # cycle 9: foreign artifact bytes + another run's sealed summary
    # in this run's dir/log). Claim the dir atomically: O_CREAT|O_EXCL
    # (+O_NOFOLLOW) on a fixed-name claim file. A second driver finding
    # a foreign LIVE claim refuses; a stale claim (claimant pid dead)
    # is taken over loudly; --force-run-dir takes over explicitly. The
    # claim is released when the run seals; a crashed run leaves a
    # stale claim for the next opener.
    _claim_run_dir(resolved, run_id, wo_sha, force)
    return resolved


_RUN_CLAIM_NAME = ".run-claim.json"
_RUN_CLAIM_LOCK_NAME = ".run-claim.lock"
# Bound on claim-file reads: our own claim bodies are ~200 bytes. Anything
# bigger is foreign; read at most this much and never block on a FIFO.
_CLAIM_MAX_BYTES = 65536


def _pid_alive(pid) -> bool:
    try:
        pid = int(pid)
    except (TypeError, ValueError):
        return False
    if pid <= 0:
        return False
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True  # exists; we may not signal it
    except OSError:
        return False
    return True


def _read_claim_bounded(claim: Path):
    """Read a claim file without following symlinks, without blocking,
    and without trusting the content.

    Opens with O_NOFOLLOW|O_NONBLOCK (a FIFO plant fails closed instead of
    hanging the reader forever), requires a regular file via fstat, reads
    at most _CLAIM_MAX_BYTES. Returns the parsed dict, or None when the
    file is missing, non-regular, a redirection, or unparseable.
    """
    try:
        fd = os.open(str(claim),
                     os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except OSError:
        return None
    try:
        try:
            if not stat.S_ISREG(os.fstat(fd).st_mode):
                return None
        except OSError:
            return None
        data = b""
        while len(data) < _CLAIM_MAX_BYTES:
            try:
                chunk = os.read(fd, 65536)
            except OSError:
                return None
            if not chunk:
                break
            data += chunk
    finally:
        try:
            os.close(fd)
        except OSError:
            pass
    try:
        parsed = json.loads(data.decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        return None
    return parsed if isinstance(parsed, dict) else None


def _claim_is_regular(claim: Path) -> bool:
    """True only for a real regular file (never a symlink, FIFO, socket,
    device, or directory). lstat-based: no redirection is followed."""
    try:
        return stat.S_ISREG(os.lstat(str(claim)).st_mode)
    except OSError:
        return False


def _takeover_claim(claim: Path, body: str, run_id: str,
                    resolved: Path) -> None:
    """Atomically replace a stale/forced claim and verify we won.

    Called with the per-dir claim lock held (see _claim_run_dir), so no
    two processes adjudicate concurrently; the atomic rename +
    post-write re-verification below are defense in depth. Write the new
    claim to a uniquely-named temp file, os.rename it over the claim
    (atomic on POSIX; rename replaces a symlink/FIFO itself rather than
    following it), then RE-READ and confirm our own run_id+pid won.
    """
    tmp = None
    try:
        fd, tmp = tempfile.mkstemp(
            dir=str(claim.parent), prefix=_RUN_CLAIM_NAME + ".takeover-")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                fh.write(body)
            # Atomic publish. Never follows a redirection: rename(2)
            # replaces the destination link itself.
            os.rename(tmp, str(claim))
            tmp = None  # renamed: no longer ours to clean up
        finally:
            if tmp is not None:
                try:
                    os.unlink(tmp)
                except OSError:
                    pass
    except OSError as exc:
        raise RunDirError(
            f"--run-dir claim takeover failed atomically: {exc}; "
            f"refusing: {resolved}") from exc
    # Post-write re-verification: the race is decided by whose bytes are
    # in the file NOW, not by who passed adjudication earlier.
    won = _read_claim_bounded(claim)
    if not (isinstance(won, dict) and won.get("run_id") == run_id
            and won.get("pid") == os.getpid()):
        winner = (won.get("run_id") if isinstance(won, dict) else "?")
        raise RunDirError(
            f"--run-dir claim lost the takeover race (winner "
            f"run_id={winner}); refusing concurrent use: {resolved}")


def _claim_run_dir(resolved: Path, run_id: str, wo_sha: str,
                   force: bool) -> None:
    """Atomically claim a run dir for this run. Raises RunDirError on a
    foreign live claim (unless force), on a lost takeover race, and on
    any non-regular claim file.

    HIGH wave19 (batch 16, cycle 45): the stale-takeover path was
    check-then-act -- two drivers racing one stale claim both passed
    adjudication before either wrote (49/120 double-wins). An atomic
    rename alone does NOT fix it (A renames, A reads "A"; B renames, B
    reads "B" -- both win). The whole adjudicate+takeover critical
    section is now serialized with an flock(LOCK_EX) on a per-dir lock
    file: the second process blocks until the first finishes, then reads
    the first's LIVE claim and refuses. The kernel releases the lock on
    process death, so a crash can never wedge the dir. The atomic
    rename + post-write re-verification remain as defense in depth.
    """
    if fcntl is None:
        raise RunDirError(
            "--run-dir claim requires POSIX flock; refusing: "
            f"{resolved}")
    claim = resolved / _RUN_CLAIM_NAME
    payload = {"run_id": run_id, "pid": os.getpid(),
               "claimed_at": _utc_iso(), "work_order_sha256": wo_sha}
    body = json.dumps(payload, sort_keys=True) + "\n"
    # Per-dir mutual exclusion for the critical section below. O_NOFOLLOW
    # + regular-file check: a planted symlink/FIFO as the lock file fails
    # closed instead of locking the wrong file or hanging.
    lock_path = resolved / _RUN_CLAIM_LOCK_NAME
    try:
        lock_fd = os.open(str(lock_path),
                          os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW
                          | os.O_NONBLOCK, 0o644)
    except OSError as exc:
        raise RunDirError(
            f"--run-dir claim lock cannot be opened safely: {exc}; "
            f"refusing: {resolved}") from exc
    try:
        try:
            if not stat.S_ISREG(os.fstat(lock_fd).st_mode):
                raise RunDirError(
                    f"--run-dir claim lock is not a regular file; "
                    f"refusing: {resolved}")
            try:
                fcntl.flock(lock_fd, fcntl.LOCK_EX)
            except OSError as exc:
                raise RunDirError(
                    f"--run-dir claim lock cannot be acquired: {exc}; "
                    f"refusing: {resolved}") from exc
            _claim_run_dir_locked(resolved, claim, body, run_id, wo_sha,
                                  force)
        finally:
            try:
                os.close(lock_fd)
            except OSError:
                pass
    except RunDirError:
        raise
    except OSError as exc:
        raise RunDirError(
            f"--run-dir claim failed: {exc}; refusing: "
            f"{resolved}") from exc


def _claim_run_dir_locked(resolved: Path, claim: Path, body: str,
                          run_id: str, wo_sha: str, force: bool) -> None:
    """Claim body with the per-dir lock held. See _claim_run_dir."""
    # MEDIUM wave19 (batch 16, cycle 45): never touch a claim file that
    # is not a regular file. A planted FIFO hung adjudication in
    # read_text() forever; a planted symlink was followed by the
    # takeover write, clobbering the link target. lstat: no redirection
    # followed, not even for the check itself.
    if claim.exists() or claim.is_symlink():
        if not _claim_is_regular(claim):
            raise RunDirError(
                f"--run-dir claim file is not a regular file; refusing: "
                f"{resolved}")
    try:
        fd = os.open(str(claim),
                     os.O_CREAT | os.O_EXCL | os.O_WRONLY | os.O_NOFOLLOW,
                     0o644)
    except FileExistsError:
        pass  # a claim exists: adjudicate below
    except OSError as exc:
        # ELOOP (planted symlink) or anything else: fail closed, never
        # follow a redirection into the claim file.
        raise RunDirError(
            f"--run-dir claim file cannot be created safely: {exc}; "
            f"refusing: {resolved}") from exc
    else:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(body)
        return
    # Adjudication: bounded, non-blocking, symlink-proof read.
    prior = _read_claim_bounded(claim)
    if isinstance(prior, dict) and prior.get("run_id") == run_id:
        return  # re-entrant: same run claiming twice
    cpid = prior.get("pid") if isinstance(prior, dict) else None
    prid = prior.get("run_id") if isinstance(prior, dict) else "?"
    if not force and _pid_alive(cpid):
        raise RunDirError(
            f"--run-dir is claimed by a live run (run_id={prid}, "
            f"pid={cpid}); refusing concurrent use: {resolved} "
            f"(use --force-run-dir to take over explicitly)")
    # Stale claim (claimant dead) or explicit --force: take over loudly
    # and ATOMICALLY (wave19 HIGH).
    print(f"warning: taking over run-dir claim (prior run_id={prid}, "
          f"pid={cpid} not alive or --force-run-dir): {resolved}",
          file=sys.stderr)
    _takeover_claim(claim, body, run_id, resolved)


def _release_run_claim(run_dir: Path) -> None:
    """Best-effort release of our run-dir claim after sealing. Only
    removes a claim owned by this process; never another run's. Never
    raises -- a release failure must not fail a sealed run."""
    try:
        claim = Path(run_dir) / _RUN_CLAIM_NAME
        # Bounded, symlink-proof read: a FIFO swapped in after claiming
        # must not hang the release (or the sealed run) forever.
        prior = _read_claim_bounded(claim)
        if not isinstance(prior, dict):
            return
        if isinstance(prior, dict) and prior.get("pid") == os.getpid():
            claim.unlink(missing_ok=True)
    except OSError as exc:
        print(f"warning: could not release run-dir claim: {exc}",
              file=sys.stderr)


if __name__ == "__main__":
    sys.exit(main())
