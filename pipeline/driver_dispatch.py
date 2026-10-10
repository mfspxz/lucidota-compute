"""PIPE-005 dispatch engine for the pipeline driver.

Goal 3 of ~/workspace/batch-compile/driver.work-order.txt: turn a scheduled
allocation list into worker attempts, one per allocation, via the PIPE-005
worker runtime (worker.t3_envelope / t2_envelope / t1_envelope,
worker.run_unit, worker.validate_response / sanitize_or_reject).

Entry point:
    dispatch_plan(scheduled_allocations, envelopes, adapter, run_dir, ...)
        -> list[worker.AttemptRecord]

Every attempt runs through worker.run_unit, so every attempt -- completed,
failed, or timed out -- emits an envelope-sealed receipt. Artifacts land in
<run-dir>/artifacts/<task_id>/.

Modes:
    --dry-run never reaches here: dispatch_plan raises DispatchError in
        dry-run mode (fail-closed; the driver lane owns the dry-run path).
    --shadow runs with a FakeAdapter (0 provider calls), executes every
        scheduled unit, AND appends one would-dispatch record per unit to
        <run-dir>/shadow-would-dispatch.jsonl.
    --live uses the injected provider adapter (injectable; stub at lane
        time). adapter=None in live mode is a plain DispatchError.

Contract (shared with the driver lane):
    allocation["assignment"] is the raw partition assignment dict produced
    by partition.partition_checklist / partition.group_related /
    allocate.assemble_t1_kit (unit with unit_id, bundle with bundle_id, kit
    with context_scope). If the driver needs assign_tiered's assignment_id,
    it sets assignment_id = unit_id / bundle_id on the partition dict before
    assigning (additive field, schema v1 sec 0.1).
    envelopes may be None (build from the allocation), a {task_id: envelope}
    mapping, or a callable(allocation) -> envelope.

Adapter interface (worker.py ADAPTER_CONTRACT):
    adapter.execute(envelope) -> dict with artifact_text, response,
    elapsed_seconds. A raising or malformed adapter is a failed attempt,
    never an escaped exception.

Zero provider calls in this module: only the injected adapter touches a
provider, and the shipped fake adapter touches nothing.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Callable

_HERE = Path(__file__).resolve().parent
if str(_HERE) not in sys.path:
    sys.path.insert(0, str(_HERE))

try:  # package import (pipeline.driver_dispatch)
    from .worker import (
        AttemptRecord,
        WorkerError,
        _check_i64,
        t1_envelope,
        t2_envelope,
        t3_envelope,
        run_unit,
    )
    from .prompts import (
        DEFAULT_PROMPT_ID,
        get as _prompt_text,
        pin as _pin_prompt,
    )
except ImportError:  # top-level import (tests run inside pipeline/)
    from worker import (
        AttemptRecord,
        WorkerError,
        _check_i64,
        t1_envelope,
        t2_envelope,
        t3_envelope,
        run_unit,
    )
    from prompts import (
        DEFAULT_PROMPT_ID,
        get as _prompt_text,
        pin as _pin_prompt,
    )

try:  # package import (pipeline.driver_dispatch)
    from .flags import killed as _kill_observed
except ImportError:  # top-level import (tests run inside pipeline/)
    from flags import killed as _kill_observed


# ---------------------------------------------------------------------------
# Errors / modes
# ---------------------------------------------------------------------------

class DispatchError(ValueError):
    """Plain error: the dispatch engine refused to proceed."""


class KillObserved(DispatchError):
    """PIPELINE_KILL was set: the emergency brake. Dispatch refused."""


def _check_not_killed() -> None:
    """Fail-closed kill check (HIGH J-001 2026-10-10): the live dispatch
    loop must honor the emergency brake, not just the synthetic canary
    path. Read at call time (flags.killed reads os.environ fresh)."""
    if _kill_observed():
        raise KillObserved(
            "PIPELINE_KILL is set: refusing dispatch (emergency brake)")


MODES = ("dry-run", "shadow", "live")


# ---------------------------------------------------------------------------
# Fake provider adapter (shadow mode + tests; 0 provider calls)
# ---------------------------------------------------------------------------

class FakeAdapter:
    """Deterministic fake provider adapter. Zero provider calls.

    behavior="ok": returns a synthetic artifact per envelope.
    behavior="reject": returns a response with a forbidden field, so
        worker.sanitize_or_reject records a failed attempt ("response_rejected").
    behavior="raise": execute() raises, so run_unit records a failed
        attempt ("adapter_exception").
    """

    def __init__(self, behavior: str = "ok", text_fn=None,
                 elapsed_seconds: float = 0.0) -> None:
        if behavior not in ("ok", "reject", "raise"):
            raise DispatchError(
                f"FakeAdapter: unknown behavior {behavior!r} (ok/reject/raise)")
        self.behavior = behavior
        self.text_fn = text_fn
        self.elapsed_seconds = elapsed_seconds
        self.calls: list[dict] = []

    def execute(self, envelope: dict) -> dict:
        self.calls.append({"envelope_id": envelope.get("envelope_id"),
                           "tier": envelope.get("tier")})
        if self.behavior == "raise":
            raise RuntimeError("fake adapter failure (synthetic)")
        if self.behavior == "reject":
            return {"artifact_text": "synthetic artifact",
                    "response": {"authority": "self-claimed"},
                    "elapsed_seconds": self.elapsed_seconds}
        text = (self.text_fn(envelope) if self.text_fn is not None
                else _synthetic_text(envelope))
        return {"artifact_text": text,
                "response": {"summary": "synthetic output; no provider used"},
                "elapsed_seconds": self.elapsed_seconds}


def _synthetic_text(envelope: dict) -> str:
    tier = envelope.get("tier")
    ref = (envelope.get("unit_ref") or envelope.get("bundle_ref")
           or envelope.get("kit_ref") or "?")
    # HIGH J-008: the T3 completion check requires the artifact to engage
    # the goal's vocabulary (non-degenerate content). Synthetic artifacts
    # echo the goal title/body so fake-adapter runs keep passing the
    # check honestly — a synthetic artifact must still look like it did
    # the work it claims.
    scope = envelope.get("context_scope") or {}
    item = scope.get("item") or {}
    goal_words = " ".join(str(item.get(k) or "") for k in ("title", "body"))
    return (
        f"synthetic artifact (fake adapter, 0 provider calls)\n"
        f"tier: {tier}\n"
        f"ref: {ref}\n"
        f"envelope_id: {envelope.get('envelope_id')}\n"
        f"goal: {goal_words.strip()}\n"
    )


# ---------------------------------------------------------------------------
# In-memory dispatch client (tests; real default is compute/dispatch.py)
# ---------------------------------------------------------------------------

class FakeDispatchClient:
    """In-memory stand-in for compute/dispatch.py. No disk, no network."""

    def __init__(self) -> None:
        self.created: list[dict] = []
        self.executing: list[str] = []
        self.completed: list[dict] = []
        self.failed: list[dict] = []
        self._seq = 0

    def create_dispatch(self, decision, task_id="", expected_artifact="",
                        deadline_seconds=0, source="", run_id=""):
        self._seq += 1
        dispatch_id = f"dsp-fake-{self._seq:04d}"
        self.created.append({"dispatch_id": dispatch_id,
                             "task_id": task_id,
                             "source": source,
                             "run_id": run_id})
        from types import SimpleNamespace
        return SimpleNamespace(dispatch_id=dispatch_id)

    def mark_executing(self, dispatch_id) -> None:
        self.executing.append(dispatch_id)

    def complete_dispatch(self, dispatch_id, artifact_path,
                          verification=None) -> dict:
        if not Path(artifact_path).is_file():
            raise DispatchError(
                f"fake complete_dispatch: artifact missing {artifact_path}")
        receipt = {"receipt_id": f"dcpt-{dispatch_id}",
                   "dispatch_id": dispatch_id, "status": "completed"}
        self.completed.append(receipt)
        return receipt

    def fail_dispatch(self, dispatch_id, reason) -> None:
        self.failed.append({"dispatch_id": dispatch_id, "reason": reason})


# ---------------------------------------------------------------------------
# Envelope building
# ---------------------------------------------------------------------------

def _default_prompt_text() -> tuple[str, dict]:
    """Pin the registry default prompt -> (text, prompt_ref pin)."""
    version, sha = _pin_prompt(DEFAULT_PROMPT_ID)
    text = _prompt_text(DEFAULT_PROMPT_ID, version)
    return text, {"prompt_id": DEFAULT_PROMPT_ID,
                  "version": version, "sha256": sha}


def build_envelope(allocation: dict,
                   t3_results: dict | None = None,
                   run_nonce: str | None = None) -> dict:
    """Build the worker tier envelope for one allocation.

    Tier 3: t3_envelope from the partition unit (pinned prompt_ref + text
    resolved from the prompts registry). Tier 2: t2_envelope with the
    bundle's t3_result_refs satisfied from t3_results (fail-closed on
    unknown refs -- t2_envelope raises). Tier 1: t1_envelope from the
    assembled kit.

    run_nonce: per-run binding sealed into the envelope (HIGH J-007).
    """
    if not isinstance(allocation, dict):
        raise DispatchError("build_envelope: allocation must be a mapping")
    tier = allocation.get("tier")
    if tier not in (1, 2, 3):
        raise DispatchError(
            f"build_envelope: tier {tier!r} rejected (tiers are 1/2/3)")
    assignment = allocation.get("assignment")
    if not isinstance(assignment, dict):
        raise DispatchError(
            f"build_envelope: allocation "
            f"{allocation.get('task_id', '?')} missing assignment dict")
    try:
        if tier == 3:
            prompt_ref = assignment.get("prompt_ref") or {}
            version, sha = _pin_prompt(str(prompt_ref.get("prompt_id")
                                           or DEFAULT_PROMPT_ID))
            text = _prompt_text(str(prompt_ref.get("prompt_id")
                                    or DEFAULT_PROMPT_ID), version)
            return t3_envelope(assignment, text, run_nonce=run_nonce)
        text, pin = _default_prompt_text()
        if tier == 2:
            merged = dict(t3_results or {})
            refs = list(assignment.get("t3_result_refs") or [])
            return t2_envelope(assignment,
                               {r: merged[r] for r in refs if r in merged},
                               text, prompt_ref=pin, run_nonce=run_nonce)
        return t1_envelope(assignment, text, prompt_ref=pin,
                           run_nonce=run_nonce)
    except (WorkerError, KeyError) as exc:
        raise DispatchError(
            f"build_envelope: cannot build tier-{tier} envelope for "
            f"{allocation.get('task_id', '?')}: {exc}") from exc


def _resolve_envelope(allocation: dict, envelopes, t3_results,
                      run_nonce: str | None = None) -> dict:
    """Envelopes: None -> build; dict -> by task_id; callable -> factory."""
    task_id = allocation.get("task_id")
    if envelopes is None:
        return build_envelope(allocation, t3_results=t3_results,
                              run_nonce=run_nonce)
    if callable(envelopes):
        envelope = envelopes(allocation)
    elif isinstance(envelopes, dict):
        if task_id not in envelopes:
            raise DispatchError(
                f"dispatch_plan: no envelope supplied for task {task_id!r}")
        envelope = envelopes[task_id]
    else:
        raise DispatchError(
            "dispatch_plan: envelopes must be None, a mapping, or a callable")
    if not isinstance(envelope, dict) or not envelope.get("envelope_id"):
        raise DispatchError(
            f"dispatch_plan: envelope for task {task_id!r} is not sealed "
            f"(missing envelope_id)")
    return envelope


# ---------------------------------------------------------------------------
# Shadow would-dispatch log
# ---------------------------------------------------------------------------

def _would_dispatch_log(run_dir: str | Path) -> Path:
    return Path(run_dir) / "shadow-would-dispatch.jsonl"


def _record_would_dispatch(run_dir: str | Path, allocation: dict,
                           envelope: dict) -> None:
    path = _would_dispatch_log(run_dir)
    path.parent.mkdir(parents=True, exist_ok=True)
    record = {
        "would_dispatch": True,
        "mode": "shadow",
        "task_id": allocation.get("task_id"),
        "tier": allocation.get("tier"),
        "unit_ref": allocation.get("unit_ref"),
        "provider": allocation.get("provider"),
        "model": allocation.get("model"),
        "envelope_id": envelope.get("envelope_id"),
    }
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(record, sort_keys=True) + "\n")


# ---------------------------------------------------------------------------
# Dispatch plan
# ---------------------------------------------------------------------------

def dispatch_plan(scheduled_allocations: list,
                  envelopes,
                  adapter,
                  run_dir: str | Path,
                  *,
                  mode: str = "live",
                  t3_results: dict | None = None,
                  now_fn=None,
                  dispatch_client=None,
                  attempt_index_map: dict | None = None,
                  timeout_seconds: int | None = None,
                  run_nonce: str | None = None) -> list[AttemptRecord]:
    """Dispatch every scheduled allocation in order via worker.run_unit.

    Returns the AttemptRecords in dispatch order. Every attempt emits an
    envelope-sealed receipt (completed / failed / timeout). Artifacts land
    in <run-dir>/artifacts/<task_id>/.

    run_nonce: per-run binding sealed into every built envelope (HIGH
    J-007). None preserves legacy deterministic envelope_ids.

    The kill switch is checked on entry (HIGH J-001): with PIPELINE_KILL
    set, dispatch_plan refuses the whole batch with KillObserved instead
    of dispatching anything.

    T3 results accumulate across the run: a completed T3 unit registers
    its unit_ref -> {artifact_ref, receipt} in the t3_results used for T2
    envelope building, so a mixed T3+T2 schedule dispatches T2 with the
    T3 evidence in context.

    attempt_index_map (optional {task_id: attempt_index}) threads the
    attempt number into run_unit: the artifact filename stem derives
    deterministically from (task_id, tier, envelope_id, attempt_index), so
    two attempts of the same task with different indices land on distinct
    paths and each sealed receipt keeps matching its own file bytes.
    Without the map every allocation dispatches at attempt_index=0
    (backwards compatible; a retry then overwrites the previous attempt's
    artifact — the C16-001 misbinding). Values must be i64 >= 0; a
    malformed map is a DispatchError, never a silent default.

    mode="dry-run" raises (the driver never dispatches on a dry run).
    mode="shadow" swaps in a FakeAdapter and logs would-dispatch records.
    mode="live" requires an injected adapter.

    timeout_seconds (None or positive int) is the per-unit deadline,
    threaded to worker.run_unit -> create_dispatch(deadline_seconds).
    None selects the worker default. Non-int / non-positive values are
    named by the worker (ValueError / WorkerError), never silent.
    """
    if mode not in MODES:
        raise DispatchError(
            f"dispatch_plan: unknown mode {mode!r} (dry-run/shadow/live)")
    if mode == "dry-run":
        raise DispatchError(
            "dispatch_plan: dry-run never dispatches (fail-closed)")
    if mode == "live" and adapter is None:
        raise DispatchError(
            "dispatch_plan: live mode requires an injected provider adapter")
    if run_dir is None or str(run_dir) == "":
        raise DispatchError("dispatch_plan: run_dir is required")
    if attempt_index_map is not None and not isinstance(
            attempt_index_map, dict):
        raise DispatchError(
            "dispatch_plan: attempt_index_map must be a mapping "
            f"(got {type(attempt_index_map).__name__})")
    _check_not_killed()

    effective_adapter = FakeAdapter() if mode == "shadow" else adapter

    run_local: dict = dict(t3_results or {})
    records: list[AttemptRecord] = []
    for allocation in (scheduled_allocations or []):
        if not isinstance(allocation, dict):
            raise DispatchError("dispatch_plan: allocation must be a mapping")
        task_id = allocation.get("task_id")
        if not task_id:
            raise DispatchError(
                "dispatch_plan: allocation missing task_id")
        tier = allocation.get("tier")
        if tier not in (1, 2, 3):
            raise DispatchError(
                f"dispatch_plan: tier {tier!r} rejected for task {task_id!r}")

        envelope = _resolve_envelope(allocation, envelopes, run_local,
                                     run_nonce=run_nonce)
        if mode == "shadow":
            _record_would_dispatch(run_dir, allocation, envelope)

        artifact_dir = Path(run_dir) / "artifacts" / str(task_id)
        artifact_dir.mkdir(parents=True, exist_ok=True)

        # C16-001: the attempt index must travel with the allocation. The
        # artifact filename stem is deterministic in (task_id, tier,
        # envelope_id, attempt_index): without the index, a retry lands on
        # the same path, overwrites the previous attempt's bytes, and
        # invalidates that attempt's sealed receipt (artifact_sha256
        # mismatch). Threading the index gives every attempt its own
        # artifact + receipt that keep verifying.
        attempt_index = 0
        if attempt_index_map is not None:
            raw_index = attempt_index_map.get(task_id, 0)
            try:
                attempt_index = _check_i64("attempt_index", raw_index)
            except ValueError as exc:
                raise DispatchError(
                    f"dispatch_plan: attempt_index_map[{task_id!r}] "
                    f"rejected: {exc}") from exc
            if attempt_index < 0:
                raise DispatchError(
                    f"dispatch_plan: attempt_index_map[{task_id!r}] "
                    "must be >= 0")

        record = run_unit(envelope, allocation, effective_adapter,
                          attempt_index=attempt_index,
                          timeout_seconds=timeout_seconds,
                          artifact_dir=artifact_dir,
                          dispatch_client=dispatch_client, now_fn=now_fn)
        records.append(record)

        if tier == 3 and record.terminal_state == "completed":
            # T2 bundles name T3 results by unit_ref (unit_id).
            run_local[str(allocation.get("unit_ref"))] = {
                "artifact_ref": record.artifact_ref,
                "receipt": record.receipt,
            }
    return records
