"""Red-team cycle 16.

C16-001 [HIGH]: dispatch_plan() hardcodes attempt_index=0 into every
run_unit() call. The driver's retry path re-invokes dispatch_plan() with the
same run_dir for the same task_id: run_unit() derives attempt_id
deterministically from (task_id, tier, envelope_id, attempt_index), so the
retry lands on the SAME artifact filename and OVERWRITES attempt 1's bytes.
The sealed receipt recorded for attempt 1 still binds artifact_sha256 of the
old bytes -> verify_receipt() reports artifact_sha256_mismatch. The sealed
history is silently invalidated by the retry the pipeline itself ordered.

C16-002: retry-loop reason events under repeated tamper (FIFO composition).
C16-003: allocator with 1000+ goal work orders (scale bound).

Zero provider calls: FakeAdapter only. Synthetic work orders only.
"""

import hashlib
import json
import os
import time
from pathlib import Path

import pytest

import driver
from driver_dispatch import (
    DispatchError,
    FakeAdapter,
    FakeDispatchClient,
    build_envelope,
    dispatch_plan,
)
from worker import AttemptRecord, verify_receipt
from allocate import QuotaCoordinator, assign_tiered, schedule_order
from partition import group_related, partition_checklist
from workorder import parse_workorder, validate_parsed


WO_1GOAL = """Objective: Prove the attempt misbinding.

Development rules:
- Preserve existing work.
- Reuse the existing stack.
- Keep deterministic logic deterministic.
- Do not exceed assigned resource limits.

Goal 1 [implement]: Write the probe unit.
Done-When: probe unit yields one artifact
"""


def _prepare(text, tmp_path):
    """Parse -> validate -> partition -> assign -> schedule. Returns dict."""
    pw, errors = parse_workorder(text, created_by="c16")
    assert pw is not None, f"parse failed: {errors}"
    assert errors == []
    ok, verrs = validate_parsed(pw)
    assert ok, f"validate failed: {verrs}"
    pw_dict = pw.to_dict()
    t3_units = partition_checklist(pw_dict)
    bundles = group_related(pw_dict, t3_units)
    t3_envs = []
    for u in t3_units:
        e = dict(u)
        e["assignment_id"] = u["unit_id"]
        t3_envs.append(e)
    t2_envs = []
    for b in bundles:
        e = dict(b)
        e["assignment_id"] = b["bundle_id"]
        t2_envs.append(e)
    coord = QuotaCoordinator(log_path=tmp_path / "quota.jsonl")
    allocs = assign_tiered(t3_envs, t2_envs, None, coord.snapshot(),
                           govern_fn=lambda p: {
                               "allowed": True,
                               "governor_receipt_ref": "gov-c16",
                               "reason_code": None},
                           coordinator=coord)
    return {"allocs": allocs, "coord": coord}


def _one_alloc(tmp_path):
    prep = _prepare(WO_1GOAL, tmp_path)
    sched = schedule_order(prep["allocs"], {})
    assert len(sched) == 1, f"expected 1 alloc, got {len(sched)}"
    return sched[0]


# ---------------------------------------------------------------------------
# C16-001 proof: the misbinding (documents the default contract)
# ---------------------------------------------------------------------------

def test_c16_retry_receipt_misbind(tmp_path):
    """Two dispatch_plan calls, different adapter text per call: without an
    attempt map both attempts land on attempt_index=0 -> same artifact path
    -> attempt 1's sealed receipt no longer matches the file bytes."""
    alloc = _one_alloc(tmp_path)
    tid = alloc["task_id"]
    texts = iter(["attempt-one-bytes", "attempt-two-bytes"])
    adapter = FakeAdapter(text_fn=lambda env: next(texts))
    envs = {tid: build_envelope(alloc)}
    run_dir = tmp_path / "run"
    dc = FakeDispatchClient()
    rec1 = dispatch_plan([alloc], envs, adapter, run_dir, mode="live",
                         dispatch_client=dc)[0]
    rec2 = dispatch_plan([alloc], envs, adapter, run_dir, mode="live",
                         dispatch_client=dc)[0]
    assert rec1.terminal_state == "completed"
    assert rec2.terminal_state == "completed"
    # The misbinding: identical path, identical (stuck) attempt index.
    assert rec1.artifact_ref == rec2.artifact_ref
    assert rec1.attempt == rec2.attempt == 0
    assert rec1.receipt["attempt_id"] == rec2.receipt["attempt_id"]
    current = Path(rec1.artifact_ref).read_bytes()
    assert current == b"attempt-two-bytes"
    assert rec1.receipt["artifact_sha256"] == hashlib.sha256(
        b"attempt-one-bytes").hexdigest()
    assert verify_receipt(rec1.receipt, envs[tid], current) == [
        "artifact_sha256_mismatch"]
    # Attempt 2's receipt is still honest against the current bytes.
    assert verify_receipt(rec2.receipt, envs[tid], current) == []


# ---------------------------------------------------------------------------
# C16-001 fix: attempt_index_map threads the attempt index through
# ---------------------------------------------------------------------------

def test_c16_retry_distinct_paths(tmp_path):
    """With attempt_index_map, retries get distinct attempt ids, distinct
    artifact paths, and every sealed receipt verifies against its own
    file bytes."""
    alloc = _one_alloc(tmp_path)
    tid = alloc["task_id"]
    texts = iter(["attempt-one-bytes", "attempt-two-bytes"])
    adapter = FakeAdapter(text_fn=lambda env: next(texts))
    envs = {tid: build_envelope(alloc)}
    env = envs[tid]
    run_dir = tmp_path / "run"
    dc = FakeDispatchClient()
    rec1 = dispatch_plan([alloc], envs, adapter, run_dir, mode="live",
                         attempt_index_map={tid: 0},
                         dispatch_client=dc)[0]
    rec2 = dispatch_plan([alloc], envs, adapter, run_dir, mode="live",
                         attempt_index_map={tid: 1},
                         dispatch_client=dc)[0]
    assert rec1.terminal_state == "completed"
    assert rec2.terminal_state == "completed"
    assert rec1.attempt == 0 and rec2.attempt == 1
    assert rec1.artifact_ref != rec2.artifact_ref
    assert rec1.receipt["attempt_id"] != rec2.receipt["attempt_id"]
    b1 = Path(rec1.artifact_ref).read_bytes()
    b2 = Path(rec2.artifact_ref).read_bytes()
    assert b1 == b"attempt-one-bytes" and b2 == b"attempt-two-bytes"
    assert verify_receipt(rec1.receipt, env, b1) == []
    assert verify_receipt(rec2.receipt, env, b2) == []
    # The receipts still bind the envelope + prompt pin (chain invariants).
    assert rec1.receipt["envelope_sha256"] == rec2.receipt["envelope_sha256"]
    assert rec1.receipt["envelope_id"] == env["envelope_id"]


def test_c16_map_malformed(tmp_path):
    """A hostile attempt_index_map fails closed with DispatchError."""
    alloc = _one_alloc(tmp_path)
    tid = alloc["task_id"]
    run_dir = tmp_path / "run"
    bad_maps = [
        [0, 1],                       # not a mapping
        "attempt-1",                  # not a mapping
        {tid: True},                  # bool is not an i64
        {tid: -1},                    # negative attempt
        {tid: "1"},                   # non-integer
        {tid: 2 ** 70},               # outside i64 range
        {tid: 1.5},                   # float
        {tid: None},                  # None
    ]
    for bad in bad_maps:
        with pytest.raises(DispatchError):
            dispatch_plan([alloc], None, FakeAdapter(), run_dir,
                          mode="live", attempt_index_map=bad,
                          dispatch_client=FakeDispatchClient())


def test_c16_map_extra_keys_ignored(tmp_path):
    """Unknown task_id keys in the map are inert; missing tasks default
    to attempt 0 (backwards compatible)."""
    alloc = _one_alloc(tmp_path)
    rec = dispatch_plan([alloc], None, FakeAdapter(), tmp_path / "run",
                        mode="live",
                        attempt_index_map={"no-such-task": 7},
                        dispatch_client=FakeDispatchClient())[0]
    assert rec.terminal_state == "completed"
    assert rec.attempt == 0


# ---------------------------------------------------------------------------
# C16-001 driver-level: the retry loop threads the attempt index
# ---------------------------------------------------------------------------

WO_RETRY = """Objective: Retry threads the attempt index.

Development rules:
- Preserve existing work.
- Reuse the existing stack.
- Keep deterministic logic deterministic.
- Do not exceed assigned resource limits.

Goal 1 [implement]: Write the flaky unit.
Done-When: flaky unit completes on retry
"""


class _FlakyAdapter(FakeAdapter):
    """Raises on the first execute() call ever, then succeeds with
    per-call distinct artifact text. Zero provider calls.

    The artifact text engages the goal's vocabulary ("flaky unit"):
    since HIGH J-008 the T3 completion check requires the artifact to
    hit the goal's keywords, so synthetic adapters must produce
    goal-relevant text like any honest worker would.
    """

    def __init__(self):
        super().__init__(behavior="ok")
        self.n = 0

    def execute(self, envelope):
        self.n += 1
        if self.n == 1:
            raise RuntimeError("synthetic first-attempt failure")
        return {"artifact_text": f"flaky unit retry-bytes-call-{self.n}: "
                f"the flaky unit now completes on retry as specified",
                "response": {"summary": "synthetic output; no provider used"},
                "elapsed_seconds": 0.0}


def _write_wo(tmp_path, text, name="wo.txt"):
    p = tmp_path / name
    p.write_text(text, encoding="utf-8")
    return str(p)


def test_c16_driver_retry_seals(tmp_path, monkeypatch):
    # MIXED: retry seals attempts (PROPERTY); exact sleep schedule pin (CHANGE-DETECTION)
    """run_exec retry: attempt 1 fails (adapter_exception, retryable),
    attempt 2 completes. The two attempts land on distinct artifact paths
    and every sealed attempt receipt matches its own file bytes.

    HIGH 2026-10-10: the degenerate T1 kit (single standalone goal, no T2
    tier) now runs after the T3 unit completes — previously it starved
    ("blocked: upstream never terminal"). The kit's own attempt is
    asserted too: it completes and its check passes (full composition).
    """
    monkeypatch.chdir(tmp_path)
    wo = _write_wo(tmp_path, WO_RETRY)
    rd = tmp_path / "runs"
    args = driver.parse_args([wo, "--live", "--run-dir", str(rd),
                              "--max-attempts", "3"])
    sleeps: list = []
    rc = driver.run_exec(args, "live", Path(wo), Path(wo).read_bytes(),
                         adapter=_FlakyAdapter(),
                         dispatch_client=FakeDispatchClient(),
                         sleep_fn=sleeps.append)
    assert rc == 0
    # HIGH J-002: the retry honored the computed backoff (RETRYABLE
    # attempt 1 -> 30s) instead of hot-looping.
    # MEDIUM J-001-residual (batch 5, cycle 13): the backoff now sleeps
    # in 1s increments re-reading PIPELINE_KILL, so the same 30s window
    # is 30 recorded 1.0s steps (kill would cut it short).
    assert sleeps == [1.0] * 30, sleeps
    receipt = (rd / "run-receipt.json")
    assert receipt.exists()
    run = json.loads(receipt.read_text(encoding="utf-8"))
    attempts = run["attempts"]
    assert len(attempts) == 3, f"expected 3 attempts, got {len(attempts)}"
    t3 = [a for a in attempts if a["tier"] == 3]
    t1 = [a for a in attempts if a["tier"] == 1]
    assert [a["attempt"] for a in t3] == [1, 2]
    assert t3[0]["terminal_state"] == "failed"
    assert t3[1]["terminal_state"] == "completed"
    refs = [a["attempt_receipt"]["artifact_ref"] for a in t3]
    assert refs[1] != "", "completed attempt must carry an artifact_ref"
    # Distinct paths: no overwrite across the retry.
    assert len(set(refs)) == 2 or refs[0] == ""
    # The degenerate kit ran and passed (not blocked).
    assert len(t1) == 1 and t1[0]["terminal_state"] == "completed"
    kit_checks = [c for c in run["checks"] if c["tier"] == 1]
    assert len(kit_checks) == 1 and kit_checks[0]["outcome"] == "pass"
    assert run["blocked"] == []
    completed = attempts[1]["attempt_receipt"]
    data = Path(completed["artifact_ref"]).read_bytes()
    assert completed["artifact_sha256"] == hashlib.sha256(data).hexdigest()
    assert data == (b"flaky unit retry-bytes-call-2: "
                     b"the flaky unit now completes on retry as specified")
    # The run receipt itself still seals.
    assert driver.verify_run_receipt(run) == []


# ---------------------------------------------------------------------------
# C16-002: tamper composition — FIFO at attempt-1's path
# ---------------------------------------------------------------------------

def _attempt_path(tmp_path, alloc, attempt_index):
    """The deterministic artifact path run_unit() will use."""
    import hashlib as _h
    env = build_envelope(alloc)
    aid = "att-" + _h.sha256("|".join(
        [str(alloc["task_id"]), str(alloc["tier"]),
         str(env["envelope_id"]), str(attempt_index)]).encode()).hexdigest()[:12]
    return (tmp_path / "run" / "artifacts" / str(alloc["task_id"])
            / (aid + ".artifact.md"))


def test_c16_fifo_attempt_retry_recovers(tmp_path):
    """A FIFO planted at attempt-1's deterministic path fails that attempt
    fast (no hang, sealed failed receipt); the retry — with the fix's
    distinct attempt index — lands on a different path and completes."""
    alloc = _one_alloc(tmp_path)
    tid = alloc["task_id"]
    fifo = _attempt_path(tmp_path, alloc, 0)
    fifo.parent.mkdir(parents=True, exist_ok=True)
    os.mkfifo(fifo)
    dc = FakeDispatchClient()
    rec1 = dispatch_plan([alloc], None, FakeAdapter(), tmp_path / "run",
                         mode="live", attempt_index_map={tid: 0},
                         dispatch_client=dc)[0]
    assert rec1.terminal_state == "failed"
    assert "artifact_write_error" in (rec1.receipt.get("failure_reason") or "")
    assert rec1.receipt["schema"].endswith("worker-attempt-receipt")
    rec2 = dispatch_plan([alloc], None, FakeAdapter(), tmp_path / "run",
                         mode="live", attempt_index_map={tid: 1},
                         dispatch_client=dc)[0]
    assert rec2.terminal_state == "completed"
    assert rec2.artifact_ref != rec1.artifact_ref
    assert Path(rec2.artifact_ref).is_file()


def test_c16_tamper_event_shape(tmp_path):
    # MIXED: tamper events recorded (PROPERTY); exact event-dict shape pin (CHANGE-DETECTION)
    """The driver's tamper event dict shape: task/tier/attempt/reason/
    artifact_ref/at — the run receipt seals exactly this list."""
    alloc = _one_alloc(tmp_path)
    rec = dispatch_plan([alloc], None, FakeAdapter(), tmp_path / "run",
                        mode="live", dispatch_client=FakeDispatchClient())[0]
    assert rec.terminal_state == "completed"
    # Hostile actor swaps the completed artifact for a FIFO post-write.
    p = Path(rec.artifact_ref)
    p.unlink()
    os.mkfifo(p)
    with pytest.raises(driver.ArtifactNotRegular):
        driver._read_unit_artifact(rec.artifact_ref)
    event = {"task_id": alloc["task_id"], "tier": alloc["tier"],
             "attempt": 1,
             "reason": "artifact_not_regular: refusing non-regular artifact",
             "artifact_ref": rec.artifact_ref, "at": "2026-10-09T00:00:00Z"}
    receipt = driver._build_run_receipt(
        run_id="r", work_order_id="w", work_order_sha256="s", mode="live",
        provider=None, plan={"allocations": []}, attempts=[], checks=[],
        dead_letters=[], blocked=[], guard_trips=[], quota_used={},
        tamper_events=[event], started_at="t0", finished_at="t1",
        wall_seconds=0.1, aborted=False)
    assert receipt["tamper_events"] == [event]


# ---------------------------------------------------------------------------
# C16-003: allocator scale — 1200-goal work order
# ---------------------------------------------------------------------------

def _big_wo(n):
    lines = ["Objective: Scale probe.",
             "",
             "Development rules:",
             "- Preserve existing work.",
             "- Reuse the existing stack.",
             "- Keep deterministic logic deterministic.",
             "- Do not exceed assigned resource limits.",
             ""]
    for i in range(1, n + 1):
        lines.append(f"Goal {i} [implement]: Implement unit {i}.")
        lines.append(f"Done-When: unit {i} implemented")
        lines.append("")
    return "\n".join(lines)


def test_c16_1200_goals_bounded(tmp_path):
    """1200 goals: parse -> validate -> partition -> assign -> schedule
    completes within a wall-clock bound. The T3 pool (limit 39) cannot
    hold 1200 units, so most are refused — but every goal must get a
    deterministic verdict (allocated or named refusal), none silently
    dropped, task_ids unique."""
    text = _big_wo(1200)
    t0 = time.monotonic()
    pw, errors = parse_workorder(text, created_by="c16")
    assert pw is not None and errors == []
    assert validate_parsed(pw)[0]
    pw_dict = pw.to_dict()
    units = partition_checklist(pw_dict)
    assert len(units) == 1200
    bundles = group_related(pw_dict, units)
    coord = QuotaCoordinator(log_path=tmp_path / "quota.jsonl")
    t3_envs = [dict(u, assignment_id=u["unit_id"]) for u in units]
    t2_envs = [dict(b, assignment_id=b["bundle_id"]) for b in bundles]
    refusals = []
    allocs = assign_tiered(t3_envs, t2_envs, None, coord.snapshot(),
                           govern_fn=lambda p: {
                               "allowed": True,
                               "governor_receipt_ref": "gov-c16",
                               "reason_code": None},
                           coordinator=coord, refusals_out=refusals)
    assert len(allocs) + len(refusals) == 1200, (
        f"{len(allocs)} allocated + {len(refusals)} refused != 1200")
    assert all(r.get("reason_code") for r in refusals), \
        "every refusal must name its reason"
    sched = schedule_order(allocs, {})
    dt = time.monotonic() - t0
    assert len(sched) == len(allocs)
    assert len({a["task_id"] for a in sched}) == len(sched)
    assert dt < 60, f"1200-goal pipeline took {dt:.1f}s"
