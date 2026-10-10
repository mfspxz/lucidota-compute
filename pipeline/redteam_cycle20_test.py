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


# ---------------------------------------------------------------------------
# J-002: retry backoff honored (see also test_c16 sleep assertion)
# ---------------------------------------------------------------------------

def test_j002_no_sleep_when_backoff_zero(tmp_path, monkeypatch):
    # VERIFICATION_FAILURE backoff is (0,0,0,0): the driver must not
    # sleep at all on the retry path -- only sleep positive backoffs.
    monkeypatch.chdir(tmp_path)
    sleeps: list = []
    wo = tmp_path / "wo.txt"
    wo.write_text(WO_ONE, encoding="utf-8")
    rd = tmp_path / "runs"
    args = driver.parse_args([str(wo), "--live", "--run-dir", str(rd),
                              "--max-attempts", "1"])
    rc = driver.run_exec(args, "live", wo, wo.read_bytes(),
                         adapter=_RogueAdapter(),
                         dispatch_client=FakeDispatchClient(),
                         sleep_fn=sleeps.append)
    assert rc == 0
    assert sleeps == [], sleeps  # rogue fails the CHECK (backoff 0)


# ---------------------------------------------------------------------------
# J-004: MAX_GOALS cap
# ---------------------------------------------------------------------------

def _big_wo(n):
    goals = "\n".join(
        f"Goal {i} [implement]: Write module {i}.\nDone-When: module {i} exists\n"
        for i in range(1, n + 1))
    return ("Objective: Big work order.\n\nDevelopment rules:\n- Probe.\n\n"
            + goals)


def test_j004_goal_bomb_rejected(tmp_path):
    # The cap is enforced by the DRIVER (_plan_core), not the format
    # validator: parsing/partitioning large goal counts stays legal.
    import workorder
    from driver import _plan_core
    import allocate
    text = _big_wo(workorder.MAX_GOALS + 1)
    plan = _plan_core(text, "0" * 64, "run-x", None,
                      allocate.QuotaCoordinator(
                          log_path=str(tmp_path / "q.jsonl")),
                      lambda p: {"allowed": True,
                                 "governor_receipt_ref": "g",
                                 "reason_code": None},
                      raw=True)
    assert plan["ok"] is False
    assert any("MAX_GOALS" in e for e in plan["errors"])


def test_j004_at_cap_accepted():
    import workorder
    pw, _ = workorder.parse_workorder(
        _big_wo(workorder.MAX_GOALS), created_by="test")
    ok, errors = workorder.validate_parsed(pw)
    assert ok is True, errors


# ---------------------------------------------------------------------------
# J-009: keyed seal
# ---------------------------------------------------------------------------

def _sealed_pair():
    rec = {"task_id": "t0", "recorded_at": "2026-10-10T00:00:00+00:00"}
    digest = driver._sha256_hex(driver._canonical_bytes(rec))
    attempts = [{"task_id": "t0", "receipt_id": "wrc-a",
                 "receipt_digest": digest, "attempt_receipt": rec}]
    sealed = driver.seal_run_receipt(
        [{"receipt_id": "wrc-a", "receipt_digest": digest}])
    return {"schema": driver.RUN_RECEIPT_SCHEMA, "attempts": attempts,
            "seal": sealed, "started_at": "2026-10-10T00:00:00+00:00",
            "finished_at": "2026-10-10T00:00:01+00:00"}


def test_j009_keyed_seal_verifies_with_key(monkeypatch):
    monkeypatch.setenv("PIPELINE_SEAL_KEY", "test-key-123")
    receipt = _sealed_pair()
    assert receipt["seal"]["keyed"] is True
    assert driver.verify_run_receipt(receipt) == []


def test_j009_keyed_seal_without_key_fails_closed(monkeypatch):
    monkeypatch.setenv("PIPELINE_SEAL_KEY", "test-key-123")
    receipt = _sealed_pair()
    monkeypatch.delenv("PIPELINE_SEAL_KEY")
    violations = driver.verify_run_receipt(receipt)
    assert "seal_key_missing" in violations


def test_j009_reseal_without_key_detected(monkeypatch):
    # The J-009 attack, end to end: the operator seals with a key; the
    # attacker (run-dir write access, no key) tampers the attempt AND
    # reseals with the public function. The operator verifies WITH the
    # key: the forged unkeyed chain does not match -> caught.
    key = b"operator-key-123"
    monkeypatch.setenv("PIPELINE_SEAL_KEY", "operator-key-123")
    receipt = _sealed_pair()
    assert receipt["seal"]["keyed"] is True
    # Attacker: consistent tamper (new receipt bytes + matching digest)
    # + public reseal (no key).
    evil_rec = {"task_id": "t0", "recorded_at": "2026-10-10T00:00:00+00:00",
                "forged": True}
    evil_digest = driver._sha256_hex(driver._canonical_bytes(evil_rec))
    receipt["attempts"][0]["attempt_receipt"] = evil_rec
    receipt["attempts"][0]["receipt_digest"] = evil_digest
    receipt["seal"] = driver.seal_run_receipt(
        [{"receipt_id": "wrc-a", "receipt_digest": evil_digest}],
        key=b"")
    assert receipt["seal"]["keyed"] is False
    # Naive verify (no key): the forgery is self-consistent -> clean.
    # Documented residual: unkeyed verification cannot tell.
    monkeypatch.delenv("PIPELINE_SEAL_KEY")
    assert driver.verify_run_receipt(receipt) == []
    # Operator verify (with key): caught.
    violations = driver.verify_run_receipt(receipt, key=key)
    assert "seal_chain_mismatch" in violations


def test_j009_unkeyed_seal_declared(monkeypatch):
    monkeypatch.delenv("PIPELINE_SEAL_KEY", raising=False)
    receipt = _sealed_pair()
    assert receipt["seal"]["keyed"] is False
    assert driver.verify_run_receipt(receipt) == []


# ---------------------------------------------------------------------------
# J-010: temporal binding
# ---------------------------------------------------------------------------

def _temporal_receipt(recorded_list):
    attempts = []
    for i, ts in enumerate(recorded_list):
        rec = {"task_id": f"t{i}", "recorded_at": ts}
        digest = driver._sha256_hex(driver._canonical_bytes(rec))
        attempts.append({"task_id": f"t{i}", "receipt_id": f"wrc-{i}",
                         "receipt_digest": digest, "attempt_receipt": rec})
    sealed = driver.seal_run_receipt(
        [{"receipt_id": a["receipt_id"],
          "receipt_digest": a["receipt_digest"]} for a in attempts])
    return {"schema": driver.RUN_RECEIPT_SCHEMA, "attempts": attempts,
            "seal": sealed,
            "started_at": "2026-10-10T10:00:00+00:00",
            "finished_at": "2026-10-10T10:05:00+00:00"}


def test_j010_in_window_monotone_passes():
    r = _temporal_receipt(["2026-10-10T10:01:00+00:00",
                           "2026-10-10T10:02:00+00:00"])
    assert driver.verify_run_receipt(r) == []


def test_j010_backdated_fails():
    r = _temporal_receipt(["2020-01-01T00:00:00+00:00"])
    violations = driver.verify_run_receipt(r)
    assert any(v.startswith("recorded_at_out_of_window") for v in violations)


def test_j010_non_monotone_fails():
    r = _temporal_receipt(["2026-10-10T10:03:00+00:00",
                           "2026-10-10T10:01:00+00:00"])
    violations = driver.verify_run_receipt(r)
    assert any(v.startswith("recorded_at_not_monotone") for v in violations)


def test_j010_unparseable_fails():
    r = _temporal_receipt(["not-a-time"])
    violations = driver.verify_run_receipt(r)
    assert any(v.startswith("recorded_at_unparseable") for v in violations)
