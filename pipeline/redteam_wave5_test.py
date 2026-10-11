"""RED-TEAM WAVE 5 acceptance tests: adversarial battery vs the pipeline.

0 provider calls. Fake adapters, fake clocks, in-memory coordinators only.
Each test names its defect id (RT5-xxx); fixed defects assert the hardened
behavior, recorded-not-fixed defects are strict-xfail (they MUST start
failing-to-pass once the next wave lands the fix).

Run: cd ~/workspace/compute/pipeline && python3 -m pytest redteam_wave5_test.py -q
"""

import hashlib
import json
import sys
import threading
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

sys.path.insert(0, ".")

import allocate
import checks
import partition
import prompts
import retry
import worker
import workorder
from allocate import QuotaCoordinator, assign_tiered
from checks import CheckResult, route_track_stop
from worker import run_unit, t3_envelope, verify_receipt


# ---------------------------------------------------------------------------
# Fakes
# ---------------------------------------------------------------------------

class Clock:
    def __init__(self):
        self.t = datetime(2026, 1, 1, tzinfo=timezone.utc)

    def now(self):
        return self.t

    def advance(self, seconds):
        self.t = self.t + timedelta(seconds=seconds)


def make_coord(tmp_path, clock=None):
    return QuotaCoordinator(log_path=str(tmp_path / "rt5-reservations.jsonl"),
                            now_fn=clock.now if clock else None)


def nvidia_pool_id(coord):
    for pid, p in coord.pools.items():
        if p["limit"] == 39:
            return pid
    raise AssertionError("no 39-limit pool seeded")


def allow_governor(proposal):
    return {"allowed": True, "governor_receipt_ref": "gr-rt5",
            "reason_code": None}


def make_t3_unit():
    sha = worker._pin_prompt("default-tier-rules")[1]
    return {
        "unit_id": "t3-rt5unit0001",
        "goal_n": 1,
        "goal_ref": "1",
        "work_order_id": "wo-rt5000000001",
        "inputs": {"title": "T", "body": "b", "context_refs": []},
        "output": {},
        "completion": "done",
        "prompt_ref": {"prompt_id": "default-tier-rules",
                       "version": "1", "sha256": sha},
    }


class FakeDispatch:
    def __init__(self):
        self.failed = None
        self.completed = None

    def create_dispatch(self, decision, **kw):
        import types
        return types.SimpleNamespace(dispatch_id="d-rt5")

    def mark_executing(self, dispatch_id):
        pass

    def fail_dispatch(self, dispatch_id, reason):
        self.failed = (dispatch_id, reason)

    def complete_dispatch(self, dispatch_id, artifact_path, verification=None):
        self.completed = (dispatch_id, artifact_path)
        return {"ok": True}


class OkAdapter:
    def __init__(self, text="did the thing", response=None):
        self.text = text
        self.response = response

    def execute(self, envelope):
        return {"artifact_text": self.text, "response": self.response,
                "elapsed_seconds": 1}


class BoomAdapter:
    def execute(self, envelope):
        raise RuntimeError("provider exploded")


def run_ok(tmp_path):
    env = t3_envelope(make_t3_unit(), "prompt text")
    alloc = {"task_id": "task-rt5", "tier": 3, "unit_ref": "t3-rt5unit0001",
             "provider": "nvidia", "model": "nvidia-nim",
             "governor_receipt_ref": "gr-rt5"}
    disp = FakeDispatch()
    rec = run_unit(env, alloc, OkAdapter(), dispatch_client=disp,
                   artifact_dir=Path(str(tmp_path)))
    return env, rec


# ---------------------------------------------------------------------------
# RT5-001: >4300-digit integers must not escape the parser
# ---------------------------------------------------------------------------

WO_HEAD = "Objective: x\n\nDevelopment rules:\n- r\n\n"


def test_rt5_giant_goal_number_plain_error():
    wo, errs = workorder.parse_workorder(
        WO_HEAD + "Goal " + "9" * 5000 + ": T\nbody\n")
    assert wo is None
    assert any("numeric contract" in e for e in errs)


def test_rt5_giant_depends_on_plain_error():
    wo, errs = workorder.parse_workorder(
        WO_HEAD + "Goal 1: A\nDepends-On: " + "9" * 5000 + "\n\nGoal 2: B\n")
    assert wo is None
    assert any("numeric contract" in e for e in errs)


def test_rt5_giant_context_ref_fails_closed():
    goal = {"depends_on": [], "group": None,
            "context_refs": ["goal:" + "9" * 5000]}
    assert partition.can_standalone(goal, {"goals": [{"n": 1}]}) is False


# ---------------------------------------------------------------------------
# RT5-002: worker-named minter, any case / non-string
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("minter", ["worker-evil", "Worker-evil", "WORKER",
                                    "wOrKeR-x", None, 123, b"worker"])
def test_rt5_minter_spoof_refused(tmp_path, minter):
    c = make_coord(tmp_path)
    r = c.reserve(nvidia_pool_id(c),
                  {"task_id": "t", "attempt_id": "a", "units": 1,
                   "minter": minter})
    assert r.get("refused") is True
    assert r["reason_code"] == "AUTHORITY_VIOLATION"


@pytest.mark.parametrize("minter", ["allocator", "pipeline-allocator",
                                    "governor"])
def test_rt5_minter_legit_allowed(tmp_path, minter):
    c = make_coord(tmp_path)
    r = c.reserve(nvidia_pool_id(c),
                  {"task_id": "t", "attempt_id": "a", "units": 1,
                   "minter": minter})
    assert not r.get("refused")


# ---------------------------------------------------------------------------
# RT5-003: raising adapter -> failed attempt + receipt, never an escape
# ---------------------------------------------------------------------------

def test_rt5_adapter_raise_is_failed_attempt(tmp_path):
    env = t3_envelope(make_t3_unit(), "prompt text")
    alloc = {"task_id": "task-rt5", "tier": 3, "unit_ref": "t3-rt5unit0001",
             "provider": "nvidia", "model": "nvidia-nim",
             "governor_receipt_ref": "gr-rt5"}
    disp = FakeDispatch()
    rec = run_unit(env, alloc, BoomAdapter(), dispatch_client=disp,
                   artifact_dir=Path(str(tmp_path)))
    assert rec.terminal_state == "failed"
    assert disp.failed is not None
    assert disp.failed[0] == "d-rt5"
    assert "adapter_exception" in rec.receipt["failure_reason"]
    assert rec.receipt["envelope_sha256"] == worker.envelope_sha256(env)


# ---------------------------------------------------------------------------
# RT5-004: str artifact_dir is honored (signature promises str | Path)
# ---------------------------------------------------------------------------

def test_rt5_str_artifact_dir_writes(tmp_path):
    env = t3_envelope(make_t3_unit(), "prompt text")
    alloc = {"task_id": "task-rt5", "tier": 3, "unit_ref": "t3-rt5unit0001",
             "provider": "nvidia", "model": "nvidia-nim",
             "governor_receipt_ref": "gr-rt5"}
    rec = run_unit(env, alloc, OkAdapter(), dispatch_client=FakeDispatch(),
                   artifact_dir=str(tmp_path))
    assert rec.terminal_state == "completed"
    assert Path(rec.artifact_ref).read_text() == "did the thing"


# ---------------------------------------------------------------------------
# RT5-005: receipt verification (anti-transplant / anti-tamper)
# ---------------------------------------------------------------------------

def test_rt5_verify_receipt_valid(tmp_path):
    env, rec = run_ok(tmp_path)
    artifact = Path(rec.artifact_ref).read_bytes()
    assert verify_receipt(rec.receipt, env, artifact) == []


def test_rt5_receipt_tampered_artifact(tmp_path):
    env, rec = run_ok(tmp_path)
    assert "artifact_sha256_mismatch" in verify_receipt(
        rec.receipt, env, b"forged bytes")


def test_rt5_verify_receipt_transplanted(tmp_path):
    env_a, rec_a = run_ok(tmp_path)
    unit_b = make_t3_unit()
    unit_b["unit_id"] = "t3-rt5unit0002"
    unit_b["goal_n"] = 2
    unit_b["goal_ref"] = "2"
    env_b = t3_envelope(unit_b, "prompt text")
    artifact = Path(rec_a.artifact_ref).read_bytes()
    violations = verify_receipt(rec_a.receipt, env_b, artifact)
    assert "envelope_sha256_mismatch" in violations
    assert "envelope_id_mismatch" in violations


def test_rt5_verify_receipt_tampered_seal(tmp_path):
    env, rec = run_ok(tmp_path)
    artifact = Path(rec.artifact_ref).read_bytes()
    bad = dict(rec.receipt)
    bad["envelope_sha256"] = "0" * 64
    assert "envelope_sha256_mismatch" in verify_receipt(bad, env, artifact)


# ---------------------------------------------------------------------------
# RT5-006: kill-switch fires from unknown state into terminal states
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("domain,terminal", [
    ("assignment", "closed"),
    ("queue", "failed"), ("queue", "completed"), ("queue", "expired"),
    ("dispatch", "failed"), ("dispatch", "completed"), ("dispatch", "expired"),
])
def test_rt5_stop_from_unknown_state(domain, terminal):
    r = route_track_stop({"task_id": "t", "state": None},
                         {"op": "stop", "domain": domain,
                          "to_state": terminal, "reason": "kill"})
    assert r.passed is True


@pytest.mark.parametrize("domain", ["assignment", "queue", "dispatch"])
def test_rt5_stop_to_nonterminal_refused(domain):
    r = route_track_stop({"task_id": "t", "state": None},
                         {"op": "stop", "domain": domain,
                          "to_state": "dispatched", "reason": "kill"})
    assert r.passed is False


def test_rt5_route_unknown_state_fails():
    r = route_track_stop({"task_id": "t", "state": None},
                         {"op": "route", "domain": "assignment",
                          "to_state": "dispatched", "reason": "x"})
    assert r.passed is False


# ---------------------------------------------------------------------------
# RT5-007: strict tri-state on CheckResult.passed
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("bad", [1, 0, "true", 1.0])
def test_rt5_tristate_rejects_nonbool(bad):
    with pytest.raises(ValueError, match="must be True, False, or None"):
        CheckResult(task_id="t", tier=1, op="compare", passed=bad,
                    evidence_refs=["abc"])


def test_rt5_checkresult_tristate_still_ok():
    for v in (True, False, None):
        refs = ["abc"] if v is True else []
        CheckResult(task_id="t", tier=1, op="compare", passed=v,
                    evidence_refs=refs)


def test_rt5_bare_boolean_evidence_rejected():
    with pytest.raises(ValueError, match="bare booleans"):
        CheckResult(task_id="t", tier=3, op="compare", passed=True,
                    evidence_refs=[True])


# ---------------------------------------------------------------------------
# RT5-008: prompt disk-index path traversal
# ---------------------------------------------------------------------------

def test_rt5_prompt_index_traversal_rejected(tmp_path):
    reg = prompts.PromptRegistry()
    text = "traversal-probe-content"
    reg.register("probe-p", "1", text,
                 hashlib.sha256(text.encode()).hexdigest())
    idxdir = tmp_path / "prompts"
    idxdir.mkdir()
    evildir = tmp_path / "prompts-evil"
    evildir.mkdir()
    (evildir / "f.txt").write_text(text)
    index = {"prompts_version": "prompts/1",
             "entries": {"probe-p": {"1": {
                 "path": "../prompts-evil/f.txt",
                 "sha256": hashlib.sha256(text.encode()).hexdigest()}}}}
    ip = idxdir / "INDEX.json"
    ip.write_text(json.dumps(index))
    errs = reg.verify_disk_index(ip)
    assert any("escapes" in e for e in errs)


def test_rt5_prompt_index_sibling_rejected(tmp_path):
    # "prompts2" startswith "prompts": the old string-prefix check passed it.
    reg = prompts.PromptRegistry()
    text = "sibling-probe-content"
    reg.register("probe-q", "1", text,
                 hashlib.sha256(text.encode()).hexdigest())
    idxdir = tmp_path / "prompts"
    idxdir.mkdir()
    sibdir = tmp_path / "prompts2"
    sibdir.mkdir()
    (sibdir / "f.txt").write_text(text)
    index = {"prompts_version": "prompts/1",
             "entries": {"probe-q": {"1": {
                 "path": "../prompts2/f.txt",
                 "sha256": hashlib.sha256(text.encode()).hexdigest()}}}}
    ip = idxdir / "INDEX.json"
    ip.write_text(json.dumps(index))
    errs = reg.verify_disk_index(ip)
    assert any("escapes" in e for e in errs)


# ---------------------------------------------------------------------------
# Tier-4 rejected everywhere (no fourth tier)
# ---------------------------------------------------------------------------

def test_rt5_tier4_rejected_allocate():
    with pytest.raises(allocate.TierViolation):
        allocate._check_tier(4)


def test_rt5_tier4_rejected_worker():
    with pytest.raises(worker.WorkerError, match="no fourth tier"):
        worker._check_tier(4)


def test_rt5_tier4_rejected_checks():
    with pytest.raises(ValueError, match="no fourth tier"):
        CheckResult(task_id="t", tier=4, op="compare", passed=False,
                    evidence_refs=[])


def test_rt5_tier4_rejected_retry():
    with pytest.raises(ValueError, match="no fourth tier"):
        retry.next_action("RETRYABLE", 1, 4)


def test_rt5_tier4_rejected_schedule():
    with pytest.raises(allocate.TierViolation):
        allocate.schedule_order([{"tier": 4, "task_id": "t",
                                  "assignment": {}}], {})


@pytest.mark.parametrize("tier", [0, -1, True, "3", 2 ** 63])
def test_rt5_bad_tier_values_rejected(tier):
    with pytest.raises((allocate.TierViolation,
                        allocate.NumericContractViolation)):
        allocate._check_tier(tier)


# ---------------------------------------------------------------------------
# Quota race: 64 threads vs limit-39 pool (must hold: no double-spend)
# ---------------------------------------------------------------------------

def test_rt5_thread_race_no_double_spend(tmp_path):
    # MIXED: no double spend (PROPERTY); exact 39-thread count pin (CHANGE-DETECTION)
    c = make_coord(tmp_path)
    pool = nvidia_pool_id(c)
    ok_count = [0]
    max_held = [0]
    lock = threading.Lock()

    def hammer(i):
        # Distinct task_id per thread: the no-double-spend property is
        # about concurrent claims against the pool limit, not about one
        # claimant taking the whole pool (the W7-B fairness cap, batch 5
        # cycle 13, intentionally refuses >10 reserves per task per 600s).
        r = c.reserve(pool, {"task_id": f"t-{i}", "attempt_id": "a",
                             "units": 1})
        with lock:
            if not r.get("refused"):
                ok_count[0] += 1
            max_held[0] = max(max_held[0], c.pools[pool]["held"])

    threads = [threading.Thread(target=hammer, args=(i,))
               for i in range(64)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert ok_count[0] == 39
    assert max_held[0] <= 39
    assert c.pools[pool]["held"] == 39


# ---------------------------------------------------------------------------
# Reservation expiry mid-flight (virtual time)
# ---------------------------------------------------------------------------

def test_rt5_reservation_expiry_midflight(tmp_path):
    clock = Clock()
    c = make_coord(tmp_path, clock)
    pool = nvidia_pool_id(c)
    r = c.reserve(pool, {"task_id": "t-slow", "attempt_id": "a1", "units": 1})
    rid = r["reservation_id"]
    assert c.pools[pool]["held"] == 1
    clock.advance(allocate.RESERVATION_TTL_S + 1)
    expired = c.sweep_expired()
    assert expired == [rid]
    assert c.pools[pool]["held"] == 0
    # Late reconcile/release after expiry: safe no-ops, never corrupt.
    assert c.reconcile(rid, 1) is None
    assert c.release(rid) is False
    # Freed capacity is reservable by the next task.
    r2 = c.reserve(pool, {"task_id": "t-next", "attempt_id": "a1", "units": 1})
    assert not r2.get("refused")


# ---------------------------------------------------------------------------
# Forged/stale terminal refs: ordering only; check ops still gate
# ---------------------------------------------------------------------------

def test_rt5_replayed_ref_gate_holds():
    bundle_alloc = {
        "task_id": "task-t2",
        "tier": 2,
        "assignment": {
            "assignment_id": "was-t2",
            "tier": 2,
            "context_scope": {
                "tier3_result_refs": ["t3-abc123def456"],
            },
        },
    }
    # A stale/forged ref from a previous run: schedule_order trusts it for
    # ORDERING (documented). The check op must still fail closed.
    sched = allocate.schedule_order([bundle_alloc],
                                    {"t3-abc123def456": True})
    assert sched == [bundle_alloc]  # ordering trusts the ref
    bundle = {"task_id": "task-t2", "item_ids": ["goal:3", "goal:4"],
              "comparisons": []}
    r = checks.check_t2_consistency(bundle, [])  # no artifacts exist
    assert r.passed is False


# ---------------------------------------------------------------------------
# FIXED (was RT5-R1): duplicate delivery is single-spend via idempotency keys.
# ---------------------------------------------------------------------------

def test_rt5_duplicate_delivery_single_spend(tmp_path):
    c = make_coord(tmp_path)
    pool = nvidia_pool_id(c)
    plan = {3: {"provider": "nvidia", "model": "nvidia-nim", "pool_id": pool}}
    env3 = {"assignment_id": "was-dup1", "tier": 3}
    kw = dict(govern_fn=allow_governor, provider_plan=plan, coordinator=c)
    assign_tiered([env3], [], None, {}, **kw)
    assign_tiered([env3], [], None, {}, **kw)  # duplicate delivery
    assert c.pools[pool]["held"] == 1
