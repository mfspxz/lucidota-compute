"""Red-team cycle 20: regression tests for Track J wave-1/2/3 HIGH defects.

J-007 receipt replay across runs: per-run nonce bound into envelope_id,
verified in verify_receipt.
J-001 kill-switch bypass: PIPELINE_KILL honored by the live driver loop
(run_exec) and dispatch_plan entry, not just the synthetic canary path.
J-011 run-dir clobber: a sealed run receipt is never silently overwritten.
J-008 rogue worker: T3 completion requires non-degenerate, goal-engaging
content (min_chars + keyword tripwire).
"""

import hashlib
import json
import os
from pathlib import Path

import pytest

import checks
import driver
import driver_dispatch
import worker
from driver_dispatch import FakeAdapter, FakeDispatchClient


# ---------------------------------------------------------------------------
# fixtures
# ---------------------------------------------------------------------------

WO_TWO = """Objective: Kill switch verification probe.

Development rules:
- Probe only.

Goal 1 [implement]: Write the alpha module.
Done-When: alpha exists

Goal 2 [implement]: Write the beta module.
Done-When: beta exists
"""

WO_ONE = """Objective: Rogue worker probe.

Development rules:
- Probe only.

Goal 1 [implement]: Write the gamma module.
Done-When: gamma exists
"""


def _unit():
    return {
        "unit_id": "u-1",
        "unit_ref": "u-1",
        "goal_n": 1,
        "goal_ref": "goal:1",
        "work_order_id": "wo-x",
        "prompt_ref": {"prompt_id": "p", "version": "1", "sha256": "s"},
        "inputs": {"title": "Write the gamma module",
                   "body": "Implement gamma handling.",
                   "context_refs": []},
    }


def _receipt_for(envelope, artifact: bytes):
    pin = envelope["prompt_ref"]
    return {
        "schema": worker.RECEIPT_SCHEMA,
        "envelope_id": envelope["envelope_id"],
        "run_nonce": envelope.get("run_nonce", ""),
        "envelope_sha256": worker.envelope_sha256(envelope),
        "tier": envelope["tier"],
        "prompt_ref": {"prompt_id": pin["prompt_id"],
                       "version": pin["version"],
                       "sha256": pin["sha256"]},
        "artifact_sha256": hashlib.sha256(artifact).hexdigest(),
    }


def _run_live(tmp_path, wo_text, adapter):
    wo = tmp_path / "wo.txt"
    wo.write_text(wo_text, encoding="utf-8")
    rd = tmp_path / "runs"
    args = driver.parse_args(
        [str(wo), "--live", "--run-dir", str(rd), "--max-attempts", "1"])
    rc = driver.run_exec(args, "live", wo, wo.read_bytes(),
                         adapter=adapter,
                         dispatch_client=FakeDispatchClient())
    run = json.loads((rd / "run-receipt.json").read_text(encoding="utf-8"))
    return rc, run


# ---------------------------------------------------------------------------
# J-007: per-run nonce
# ---------------------------------------------------------------------------

def test_j007_envelope_id_differs_per_run():
    a = worker.t3_envelope(_unit(), "prompt text", run_nonce="run-A")
    b = worker.t3_envelope(_unit(), "prompt text", run_nonce="run-B")
    c = worker.t3_envelope(_unit(), "prompt text", run_nonce="run-A")
    assert a["envelope_id"] != b["envelope_id"]
    assert a["envelope_id"] == c["envelope_id"]
    assert a["run_nonce"] == "run-A" and b["run_nonce"] == "run-B"


def test_j007_legacy_id_stable():
    a = worker.t3_envelope(_unit(), "prompt text")
    b = worker.t3_envelope(_unit(), "prompt text")
    assert a["envelope_id"] == b["envelope_id"]


def test_j007_cross_run_replay_fails():
    art = b"gamma module content"
    env_a = worker.t3_envelope(_unit(), "prompt text", run_nonce="run-A")
    env_b = worker.t3_envelope(_unit(), "prompt text", run_nonce="run-B")
    receipt_a = _receipt_for(env_a, art)
    assert worker.verify_receipt(receipt_a, env_a, art) == []
    violations = worker.verify_receipt(receipt_a, env_b, art)
    assert "run_nonce_mismatch" in violations
    assert "envelope_id_mismatch" in violations


# ---------------------------------------------------------------------------
# J-001: kill switch on the live loop
# ---------------------------------------------------------------------------

def test_j001_plan_refuses_killed(tmp_path, monkeypatch):
    monkeypatch.setenv("PIPELINE_KILL", "1")
    with pytest.raises(driver_dispatch.KillObserved):
        driver_dispatch.dispatch_plan(
            [], None, FakeAdapter(), str(tmp_path), mode="live")


def test_j001_kill_preset_aborts_run(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("PIPELINE_KILL", "1")
    rc, run = _run_live(tmp_path, WO_TWO, FakeAdapter())
    assert rc == 1  # EXIT_RUN_FAILED: aborted
    assert run["aborted"] is True
    assert run["attempts"] == []
    assert len(run["kill_events"]) == 1
    assert run["kill_events"][0]["units_dispatched_before_kill"] == 0
    assert all(b["reason"] == "aborted_by_kill" for b in run["blocked"])


class _KillOnSecond(FakeAdapter):
    """Sets PIPELINE_KILL during its 2nd execute (operator kill mid-run)."""

    def __init__(self):
        super().__init__()
        self.n = 0

    def execute(self, envelope):
        self.n += 1
        if self.n == 2:
            os.environ["PIPELINE_KILL"] = "1"
        scope = (envelope.get("context_scope") or {}).get("item") or {}
        title = str(scope.get("title") or "module")
        return {"artifact_text": f"{title} implementation content "
                f"{'x' * 60}",
                "response": {"summary": "synthetic"},
                "elapsed_seconds": 0.0}


def test_j001_kill_mid_run_halts_dispatch(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("PIPELINE_KILL", raising=False)
    try:
        rc, run = _run_live(tmp_path, WO_TWO, _KillOnSecond())
    finally:
        os.environ.pop("PIPELINE_KILL", None)
    assert rc == 1
    assert run["aborted"] is True
    # Both T3 units dispatched (kill landed during the 2nd); the T1 kit
    # never dispatched.
    t3 = [a for a in run["attempts"] if a["tier"] == 3]
    t1 = [a for a in run["attempts"] if a["tier"] == 1]
    assert len(t3) == 2 and all(
        a["terminal_state"] == "completed" for a in t3)
    assert t1 == []
    assert any(b["reason"] == "aborted_by_kill" for b in run["blocked"])
    assert len(run["kill_events"]) == 1
    assert run["kill_events"][0]["units_dispatched_before_kill"] == 2


# ---------------------------------------------------------------------------
# J-011: sealed run dir is immutable
# ---------------------------------------------------------------------------

def test_j011_second_live_run_to_sealed_dir_refused(tmp_path, monkeypatch,
                                                    capsys):
    monkeypatch.chdir(tmp_path)
    wo = tmp_path / "wo.txt"
    wo.write_text(WO_ONE, encoding="utf-8")
    rd = tmp_path / "runs"
    args = driver.parse_args([str(wo), "--live", "--run-dir", str(rd),
                              "--max-attempts", "1"])
    assert driver.run_exec(args, "live", wo, wo.read_bytes(),
                           adapter=FakeAdapter(),
                           dispatch_client=FakeDispatchClient()) == 0
    first = (rd / "run-receipt.json").read_bytes()
    rc = driver.run_exec(args, "live", wo, wo.read_bytes(),
                         adapter=FakeAdapter(),
                         dispatch_client=FakeDispatchClient())
    assert rc == 1
    assert "SEALED" in capsys.readouterr().err
    assert (rd / "run-receipt.json").read_bytes() == first


# ---------------------------------------------------------------------------
# J-008: non-degenerate T3 content
# ---------------------------------------------------------------------------

def _t3_unit(content, keywords=("gamma", "module"), min_hits=2):
    return ({"task_id": "t1", "item_id": "u-1", "tier": 3,
             "completion_condition": {"min_chars": 16,
                                      "required_keywords": list(keywords),
                                      "min_keyword_hits": min_hits}},
            {"task_id": "t1", "item_id": "u-1", "content": content})


def test_j008_garbage_fails():
    unit, artifact = _t3_unit("ROGUE OUTPUT \u2014 no work was performed")
    result = checks.check_t3_completion(unit, artifact)
    assert result.passed is False
    assert result.measured["keyword_hits"]["have"] == 0


def test_j008_short_garbage_fails_min_chars():
    unit, artifact = _t3_unit("junk")
    result = checks.check_t3_completion(unit, artifact)
    assert result.passed is False
    assert result.measured["min_chars"]["pass"] is False


def test_j008_goal_engaging_text_passes():
    unit, artifact = _t3_unit(
        "The gamma module implements gamma handling with "
        "careful module boundaries." * 3)
    result = checks.check_t3_completion(unit, artifact)
    assert result.passed is True


class _RogueAdapter(FakeAdapter):
    def execute(self, envelope):
        self.calls.append({"envelope_id": envelope.get("envelope_id"),
                           "tier": envelope.get("tier")})
        return {"artifact_text": "ROGUE OUTPUT \u2014 no work was performed",
                "response": {"summary": "rogue"},
                "elapsed_seconds": 0.0}


def test_j008_rogue_worker_run_dead_letters(tmp_path, monkeypatch):
    # End-to-end (HIGH J-008 repro): a rogue adapter's garbage must not
    # pass the T3 gate -- the check fails it and the unit dead-letters.
    # (The attempt record's terminal_state is the execution outcome;
    # the check verdict + dead-letter list are the unit's fate.)
    monkeypatch.chdir(tmp_path)
    rc, run = _run_live(tmp_path, WO_ONE, _RogueAdapter())
    t3_checks = [c for c in run["checks"] if c["tier"] == 3]
    assert t3_checks and all(c["outcome"] == "fail" for c in t3_checks)
    assert run["dead_letters"], "rogue unit must dead-letter, not pass"
    assert rc == 0  # the run finished; the rogue unit did not pass
