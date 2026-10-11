"""Red-team cycle 19: adversarial check-function seam, ENOSPC append,
10k-allocation shadow plan, 0-goal driver run, gemini RecursionError.

C19-001: adapters/gemini.py json.loads on the raw provider HTTP body gets
  the C17-001 treatment -- hostile deeply-nested body is a named
  "invalid" Execution, never a raw RecursionError escape.
C19-002: compare_against_policy's oracle is UNTRUSTED: a raising oracle
  must fail closed (was: raw escape); hostile huge outputs are capped.
C19-003: shadow receipt/plan append under simulated ENOSPC -> named
  ShadowError, never raw OSError; locks released, next append works.
C19-004: build_shadow_plan with 10k allocations -- bounded time,
  well-formed plan, cap holds at default max_units.
C19-005: driver run with a 0-goal work order -- plain error, exit 1,
  no traceback.
"""
from __future__ import annotations

import errno
import json
import sys
import time
import urllib.request
from pathlib import Path
from unittest import mock

import pytest

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from pipeline import checks
from pipeline import shadow
from pipeline import workorder


# ---------------------------------------------------------------------------
# C19-001: gemini adapter hostile nesting
# ---------------------------------------------------------------------------

def _gemini_with_mocks(monkeypatch):
    from adapters import gemini
    monkeypatch.setattr(gemini, "_read_key", lambda: "TESTKEY")
    import types as _t
    fake_rpm = _t.ModuleType("gemini_rpm")
    fake_rpm.acquire = lambda: (True, {"retry_after_s": 0})
    monkeypatch.setitem(sys.modules, "gemini_rpm", fake_rpm)
    seen = {}
    fake_ledger = _t.ModuleType("ledger")
    fake_ledger.record = lambda ex: seen.setdefault("ex", ex)
    fake_ledger.request_hash_for = lambda sid, prompt: "rh-test"
    monkeypatch.setitem(sys.modules, "ledger", fake_ledger)
    return gemini, seen


def _fake_urlopen(monkeypatch, body: bytes, status: int = 200):
    class _Resp:
        def read(self):
            return body
    monkeypatch.setattr(
        urllib.request, "urlopen",
        lambda req, timeout=None: type("_R", (), {
            "read": lambda self: body, "status": status})())


def test_c19_gemini_hostile_nesting_named(monkeypatch):
    gemini, seen = _gemini_with_mocks(monkeypatch)
    hostile = ("[" * 60000 + "]" * 60000).encode()
    _fake_urlopen(monkeypatch, hostile)
    ex = gemini.execute(model="m", prompt="p", max_tokens=8, timeout=5)
    assert ex.status == "invalid"
    assert "RecursionError" in ex.error["message"]
    assert "hostile nesting" in ex.error["message"]
    assert seen.get("ex") is ex  # ledger recorded the failure


def test_c19_gemini_valid_body_still_ok(monkeypatch):
    gemini, _ = _gemini_with_mocks(monkeypatch)
    body = (b'{"candidates":[{"content":{"parts":[{"text":"hi"}]}}],'
            b'"usageMetadata":{"promptTokenCount":1}}')
    _fake_urlopen(monkeypatch, body)
    ex = gemini.execute(model="m", prompt="p", max_tokens=8, timeout=5)
    assert ex.status == "success"


# ---------------------------------------------------------------------------
# C19-002: adversarial policy oracle
# ---------------------------------------------------------------------------

def _task():
    return {"task_id": "t19"}


def _decision():
    return {"policy_ref": "pol-1"}


def test_c19_oracle_raise_fails_closed():
    def boom(task, decision):
        raise RuntimeError("oracle exploded")
    res = checks.compare_against_policy(_task(), _decision(), oracle=boom)
    assert res.passed is False
    assert res.measured["reason"] == "oracle_exception:RuntimeError"


def test_c19_oracle_raise_valueerror_named():
    def boom(task, decision):
        raise ValueError("bad")
    res = checks.compare_against_policy(_task(), _decision(), oracle=boom)
    assert res.passed is False
    assert res.measured["reason"] == "oracle_exception:ValueError"


def test_c19_oracle_systemexit_named():
    def die(task, decision):
        raise SystemExit(3)
    res = checks.compare_against_policy(_task(), _decision(), oracle=die)
    assert res.passed is False
    assert res.measured["reason"] == "oracle_system_exit"


def test_c19_oracle_kbinterrupt_recorded_reraises():
    def intr(task, decision):
        raise KeyboardInterrupt()
    with pytest.raises(KeyboardInterrupt):
        checks.compare_against_policy(_task(), _decision(), oracle=intr)


def test_c19_oracle_huge_output_capped():
    def huge(task, decision):
        return {"verdict": False, "evidence_refs": [],
                "measured": {"blob": "x" * (2 << 20)}}
    res = checks.compare_against_policy(_task(), _decision(), oracle=huge)
    assert res.passed is False
    assert res.measured["reason"] == "oracle_result_too_large"


def test_c19_oracle_deep_nesting_unserializable():
    inner = cur = {}
    for _ in range(100000):
        cur["n"] = {}
        cur = cur["n"]
    def nested(task, decision):
        return {"verdict": False, "evidence_refs": [],
                "measured": {"deep": inner}}
    res = checks.compare_against_policy(_task(), _decision(), oracle=nested)
    assert res.passed is False
    assert res.measured["reason"].startswith(
        "oracle_result_unserializable:RecursionError")


def test_c19_oracle_unserializable_value_named():
    def bad(task, decision):
        return {"verdict": False, "evidence_refs": [],
                "measured": {"obj": object()}}
    res = checks.compare_against_policy(_task(), _decision(), oracle=bad)
    assert res.passed is False
    assert res.measured["reason"].startswith("oracle_result_unserializable:")


def test_c19_oracle_under_cap_proceeds():
    def small(task, decision):
        return {"verdict": False, "evidence_refs": [],
                "measured": {f"k{i}": i for i in range(100)}}
    res = checks.compare_against_policy(_task(), _decision(), oracle=small)
    assert res.passed is False
    assert res.measured.get("reason") != "oracle_result_too_large"
    assert res.measured["k0"] == 0


def test_c19_oracle_wrong_types_still_fail():
    res = checks.compare_against_policy(_task(), _decision(),
                                       oracle=lambda t, d: [1, 2])
    assert res.passed is False
    assert res.measured["reason"] == "oracle_result_not_dict"
    res = checks.compare_against_policy(
        _task(), _decision(),
        oracle=lambda t, d: {"verdict": 1, "evidence_refs": [],
                             "measured": {}})
    assert res.measured["reason"] == "oracle_verdict_malformed"


def test_c19_backend_evil_bool_fails_closed():
    class _Evil:
        def __bool__(self):
            raise RuntimeError("bool exploded")
    res = checks.route_track_stop(
        {"task_id": "t19", "state": "queued"},
        {"op": "track", "domain": "queue", "to_state": "dispatched",
         "reason": "x"},
        backend=lambda tid, st: _Evil())
    assert res.passed is False
    assert res.measured["backend_error"] == "RuntimeError"


# ---------------------------------------------------------------------------
# C19-003: shadow append under simulated ENOSPC
# ---------------------------------------------------------------------------

def _enospc(*args, **kwargs):
    raise OSError(errno.ENOSPC, "No space left on device")


def test_c19_shadow_append_enospc_named(tmp_path):
    target = tmp_path / "receipts.jsonl"
    with mock.patch("os.write", side_effect=_enospc):
        with pytest.raises(shadow.ShadowError) as ei:
            shadow._append(target, {"a": 1})
    assert "ENOSPC" in str(ei.value) or "No space" in str(ei.value)


def test_c19_shadow_append_recovers_after_enospc(tmp_path):
    target = tmp_path / "receipts.jsonl"
    with mock.patch("os.write", side_effect=_enospc):
        with pytest.raises(shadow.ShadowError):
            shadow._append(target, {"a": 1})
    # Locks released: the next append works and the file holds one line.
    shadow._append(target, {"a": 2})
    lines = target.read_text().strip().splitlines()
    assert len(lines) == 1
    assert json.loads(lines[0])["a"] == 2


def test_c19_plan_append_enospc_named(tmp_path):
    recs = [{"task_id": f"q-{i}", "status": "queued"} for i in range(3)]
    with mock.patch("os.write", side_effect=_enospc):
        with pytest.raises(shadow.ShadowError):
            shadow.build_shadow_plan(
                queue_records=recs, quota_observation={},
                govern_fn=lambda p: {"allowed": True,
                                    "governor_receipt_ref": "g",
                                    "reason_code": None},
                cycle=1, window_id="enospc",
                plans_path=tmp_path / "plans.jsonl",
                shadow_log_dir=tmp_path)


# ---------------------------------------------------------------------------
# C19-004: 10k-allocation shadow plan (performance + correctness)
# ---------------------------------------------------------------------------

def _gov_ok(proposal):
    return {"allowed": True, "governor_receipt_ref": "gov-test",
            "reason_code": None}


def test_c19_plan_10k_bounded(tmp_path):
    # MIXED: 10k bounded (PROPERTY); dt<300 perf pin (CHANGE-DETECTION)
    recs = [{"task_id": f"q-{i:05d}", "status": "queued"}
            for i in range(10000)]
    t0 = time.time()
    plan = shadow.build_shadow_plan(
        queue_records=recs, quota_observation={},
        govern_fn=_gov_ok, cycle=7, window_id="big",
        plans_path=tmp_path / "plans.jsonl",
        shadow_log_dir=tmp_path, max_units=10000)
    dt = time.time() - t0
    # Measured 2026-10-09: ~165s for 10k units (~16ms/unit, dominated by
    # the quota coordinator's per-record fsync). Correctness holds; the
    # per-allocation fsync cost is a durability tradeoff, not a defect at
    # Phase-1 volumes (32 units ~= 0.5s). Design note R23: batch the quota
    # log if 10k-unit plans ever become routine.
    assert dt < 300, f"10k plan took {dt:.1f}s"
    allocs = plan["allocations"]
    refusals = plan["refusals"]
    assert len(allocs) + len(refusals) == 10000
    assert plan["allocator_crashes"] == 0
    assert plan["queue_observed"]["queued_total"] == 10000
    # Plan sealed onto the chained plans file.
    plans = [json.loads(line) for line in
             (tmp_path / "plans.jsonl").read_text().strip().splitlines()]
    assert shadow.verify_plan_chain(plans) == []


def test_c19_plan_default_cap_holds(tmp_path):
    recs = [{"task_id": f"q-{i:05d}", "status": "queued"}
            for i in range(10000)]
    plan = shadow.build_shadow_plan(
        queue_records=recs, quota_observation={},
        govern_fn=_gov_ok, cycle=8, window_id="bigcap",
        plans_path=tmp_path / "plans.jsonl",
        shadow_log_dir=tmp_path)
    assert (len(plan["allocations"]) + len(plan["refusals"])
            == shadow.MAX_PLAN_UNITS == 32)
    assert plan["queue_observed"]["queued_total"] == 10000


# ---------------------------------------------------------------------------
# C19-005: driver run with a 0-goal work order
# ---------------------------------------------------------------------------

_ZERO_GOAL_WO = "Objective: do nothing\n\nDevelopment rules:\n- none\n"


def test_c19_zero_goals_parse_error():
    wo, errors = workorder.parse_workorder(_ZERO_GOAL_WO)
    assert wo is None
    assert errors == ["workorder: zero goals"]


def test_c19_zero_goals_driver_cli(tmp_path, capsys):
    from pipeline import driver
    wo_file = tmp_path / "empty.wo.txt"
    wo_file.write_text(_ZERO_GOAL_WO)
    rc = driver.main(["--dry-run", str(wo_file),
                      "--run-dir", str(tmp_path / "run")])
    assert rc == driver.EXIT_RUN_FAILED
    err = capsys.readouterr().err
    assert "zero goals" in err
    assert "Traceback" not in err
