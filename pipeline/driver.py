"""pipeline.driver — CLI driver for the batch-compile pipeline.

Work order (Goals 1+2, ~/workspace/batch-compile/driver.work-order.txt):
  Goal 1: argparse CLI skeleton. Positional work-order file; exactly one of
          --dry-run / --shadow / --live; --provider, --run-dir,
          --timeout-secs, --max-attempts. Exit codes 0/1/2.
  Goal 2: dry-run path — parse_workorder -> validate_parsed ->
          partition_checklist -> group_related -> assemble_t1_kit ->
          assign_tiered -> schedule_order, using the EXISTING modules.
          Prints the plan; zero dispatch, zero provider calls, zero quota
          reservation.

Modes:
  --dry-run : plan only. No dispatch, no provider calls, no quota spend.
  --shadow  : (lane B) plan + compare, no real dispatch.
  --live    : (lane B) full dispatch.

Exit codes: 0 success, 1 run failed, 2 usage error.

0 provider calls. Deterministic logic stays deterministic: same work-order
bytes + same seed plan -> same task_ids, same structural order (run_id and
reservation ids carry the per-run stamp only).
"""

from __future__ import annotations

import argparse
import hashlib
import sys
from datetime import datetime, timezone
from pathlib import Path

try:  # `python3 -m pipeline.driver` from ~/workspace/compute
    from pipeline import allocate, partition, workorder
except ImportError:  # pytest run from inside pipeline/ (sys.path has ".")
    import allocate
    import partition
    import workorder

EXIT_OK = 0
EXIT_RUN_FAILED = 1
EXIT_USAGE = 2

ASSIGNMENT_SCHEMA = "lucidota-sched/1#worker-assignment-envelope"

SPECS_REF_DRYRUN = "dry-run:none"
CONSTRAINTS_REF_DRYRUN = "dry-run:none"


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
                      help="plan + shadow compare against synthetic adapters, "
                           "no real dispatch")
    mode.add_argument("--live", action="store_true",
                      help="full dispatch through real provider adapters")
    p.add_argument("--provider", default=None,
                   help="override provider for every tier in the dry-run plan")
    p.add_argument("--run-dir", default=None,
                   help="run directory (default: ./runs/<run_id>)")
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
# Dry-run planning pieces (Goal 2)
# ---------------------------------------------------------------------------

def _utc_stamp() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def make_run_id(wo_sha256: str) -> str:
    return f"run-{_utc_stamp()}-{wo_sha256[:8]}"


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


def plan_dry_run(wo_text: str, wo_sha256: str, run_id: str,
                 provider: str | None = None) -> dict:
    """Run the full plan pipeline. Returns a plan dict (no dispatch)."""
    pw, errors = workorder.parse_workorder(wo_text, created_by="pipeline-driver")
    if pw is None:
        return {"ok": False, "errors": list(errors)}
    ok, verrs = workorder.validate_parsed(pw)
    if not ok:
        return {"ok": False, "errors": list(verrs)}
    pw_dict = pw.to_dict()

    t3_units = partition.partition_checklist(pw_dict)
    t2_bundles = partition.group_related(pw_dict, t3_units)

    t3_envs = [_t3_envelope(u, run_id) for u in t3_units]
    t2_envs = [_t2_envelope(b, run_id) for b in t2_bundles]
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

    coordinator = DryRunQuotaCoordinator()
    provider_plan = None
    if provider:
        provider_plan = {
            tier: {"provider": provider, "model": "dry-run",
                   "pool_id": f"dry-{provider}"}
            for tier in (1, 2, 3)
        }

    refusals: list = []
    allocations = allocate.assign_tiered(
        t3_envs, t2_envs, t1_kit, coordinator.snapshot(),
        govern_fn=_dry_run_governor(),
        provider_plan=provider_plan,
        coordinator=coordinator,
        refusals_out=refusals,
    )
    # Structural schedule projection: what schedule_order admits with zero
    # terminal results (dispatchable at t=0).
    runnable_now = allocate.schedule_order(allocations, {})

    return {
        "ok": True,
        "run_id": run_id,
        "work_order_id": pw_dict.get("work_order_id", ""),
        "objective": pw_dict.get("objective", ""),
        "work_order_sha256": wo_sha256,
        "n_goals": len(pw_dict.get("goals", [])),
        "t3_units": len(t3_units),
        "t2_bundles": len(t2_bundles),
        "t1_kit": 1,
        "allocations": allocations,
        "runnable_at_t0": runnable_now,
        "refusals": refusals,
        "provider_plan_used": (
            provider_plan if provider_plan is not None
            else coordinator.default_provider_plan
        ),
        "dry_quota_requests": coordinator.dry_requests,
    }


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
    order = {3: 0, 2: 1, 1: 2}
    for a in sorted(plan["allocations"],
                    key=lambda x: (order.get(x.get("tier"), 9),
                                   x.get("task_id", ""))):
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
    return EXIT_OK


# ---------------------------------------------------------------------------
# main (Goal 1)
# ---------------------------------------------------------------------------

def _not_implemented(mode: str) -> int:
    print(f"error: --{mode} is not implemented in this lane "
          f"(Goals 1+2: CLI skeleton + dry-run only)", file=sys.stderr)
    return EXIT_RUN_FAILED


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
    if mode == "dry-run":
        return run_dry_run(args, wo_path, wo_bytes)
    return _not_implemented(mode)


if __name__ == "__main__":
    sys.exit(main())
