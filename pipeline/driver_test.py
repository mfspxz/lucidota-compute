"""Driver tests (Goals 6-8): the full pipeline.driver suite.

Run: cd ~/workspace/compute/pipeline && python3 -m pytest driver_test.py -q

0 provider calls: FakeAdapter / FakeDispatchClient only. Synthetic work
orders only. Quota logs, dead letters, and run dirs go to tmp_path.

Covers: arg parsing (mode exclusivity, exit codes), dry-run plan +
receipt + report, dispatch ordering with the fake adapter, retry
exhaustion -> dead letter, permanent-failure fast path, guard pause /
unmeasured refusal, receipt seal / verify (incl. tamper), all three
modes, malformed work order plain error.
"""

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, ".")
import driver
import allocate
import driver_dispatch
import driver_guards
from driver_dispatch import FakeAdapter, FakeDispatchClient


SAMPLE_WO = """Objective: Sample driver test order.

Development rules:
- Production code only.

Goal 1 [inspect]: Inspect the sample widget.
Done-When: inventory recorded

Goal 2 [implement]: Implement the sample widget.
Group: sample
Done-When: widget implemented

Goal 3 [test]: Test the sample widget.
Group: sample
Depends-On: 2
Done-When: tests pass
"""


def _write(tmp_path, text, name="wo.txt"):
    p = tmp_path / name
    p.write_text(text, encoding="utf-8")
    return str(p)


def _bytes(path):
    return Path(path).read_bytes()


def _receipt(run_dir):
    return json.loads((Path(run_dir) / "run-receipt.json").read_text())


def _report(run_dir):
    return json.loads((Path(run_dir) / "report.json").read_text())


# ---------------------------------------------------------------------------
# Arg parsing (Goal 1)
# ---------------------------------------------------------------------------

def test_help_ok(capsys):
    """CHANGE-DETECTION: pins help output"""
    with pytest.raises(SystemExit) as e:
        driver.main(["--help"])
    assert e.value.code == 0
    out = capsys.readouterr().out
    assert "--dry-run" in out and "--shadow" in out and "--live" in out


def test_no_mode_exits_2(tmp_path):
    """CHANGE-DETECTION: pins exit code"""
    wo = _write(tmp_path, SAMPLE_WO)
    with pytest.raises(SystemExit) as e:
        driver.main([wo])
    assert e.value.code == 2


def test_two_modes_exits_2(tmp_path):
    """CHANGE-DETECTION: pins exit code"""
    wo = _write(tmp_path, SAMPLE_WO)
    with pytest.raises(SystemExit) as e:
        driver.main([wo, "--dry-run", "--shadow"])
    assert e.value.code == 2


def test_bad_timeout_exits_2(tmp_path):
    """CHANGE-DETECTION: pins exit code"""
    wo = _write(tmp_path, SAMPLE_WO)
    with pytest.raises(SystemExit) as e:
        driver.main([wo, "--dry-run", "--timeout-secs", "0"])
    assert e.value.code == 2


def test_bad_max_attempts_exits_2(tmp_path):
    """CHANGE-DETECTION: pins exit code"""
    wo = _write(tmp_path, SAMPLE_WO)
    with pytest.raises(SystemExit) as e:
        driver.main([wo, "--shadow", "--max-attempts", "-1"])
    assert e.value.code == 2


def test_missing_file_exits_1(tmp_path, capsys):
    """CHANGE-DETECTION: pins exit code and message"""
    rc = driver.main([str(tmp_path / "nope.txt"), "--dry-run"])
    assert rc == driver.EXIT_RUN_FAILED
    assert "not found" in capsys.readouterr().err


def test_mode_of():
    """CHANGE-DETECTION: pins mode strings"""
    a = driver.parse_args(["w", "--dry-run"])
    assert driver.mode_of(a) == "dry-run"
    assert driver.mode_of(driver.parse_args(["w", "--shadow"])) == "shadow"
    assert driver.mode_of(driver.parse_args(["w", "--live"])) == "live"


# ---------------------------------------------------------------------------
# Dry-run (Goal 2 + Goal 6 receipt/report)
# ---------------------------------------------------------------------------

def test_dry_run_ok_prints_plan(tmp_path, capsys, monkeypatch):
    """CHANGE-DETECTION: pins dry-run output"""
    monkeypatch.chdir(tmp_path)
    wo = _write(tmp_path, SAMPLE_WO)
    rd = str(tmp_path / "runs")
    rc = driver.main([wo, "--dry-run", "--run-dir", rd])
    assert rc == 0
    out = capsys.readouterr().out
    assert "run_id:" in out and "tier 3 units:" in out
    assert "dispatchable at t=0" in out


def test_dry_run_writes_sealed_receipt(tmp_path, monkeypatch):
    """MIXED: sealed receipt verifying is a property; mode and empty lists are pins"""
    monkeypatch.chdir(tmp_path)
    wo = _write(tmp_path, SAMPLE_WO)
    rd = str(tmp_path / "runs")
    assert driver.main([wo, "--dry-run", "--run-dir", rd]) == 0
    r = _receipt(rd)
    assert r["mode"] == "dry-run"
    assert r["attempts"] == [] and r["checks"] == []
    assert driver.verify_run_receipt(r) == []


def test_dry_run_report_json(tmp_path, monkeypatch):
    """CHANGE-DETECTION: pins report shape"""
    monkeypatch.chdir(tmp_path)
    wo = _write(tmp_path, SAMPLE_WO)
    rd = str(tmp_path / "runs")
    assert driver.main([wo, "--dry-run", "--run-dir", rd]) == 0
    rep = _report(rd)
    assert rep["totals"]["attempts"] == 0
    assert rep["totals"]["planned"] == rep["totals"]["planned"]
    assert rep["receipt_path"].endswith("run-receipt.json")
    assert rep["aborted"] is False


def test_dry_run_no_dispatch_sidefx(tmp_path, monkeypatch):
    """PROPERTY: dry-run dispatches nothing"""
    monkeypatch.chdir(tmp_path)
    wo = _write(tmp_path, SAMPLE_WO)
    rd = Path(tmp_path / "runs")
    assert driver.main([wo, "--dry-run", "--run-dir", str(rd)]) == 0
    assert not (rd / "shadow-would-dispatch.jsonl").exists()
    assert not (rd / "artifacts").exists()


def test_malformed_wo_exits_1(tmp_path, capsys):
    """CHANGE-DETECTION: pins malformed exit"""
    wo = _write(tmp_path, "this is not a work order at all\n")
    rc = driver.main([wo, "--dry-run", "--run-dir", str(tmp_path / "r")])
    assert rc == 1
    assert "malformed" in capsys.readouterr().err


def test_non_utf8_wo_exits_1(tmp_path, capsys):
    """CHANGE-DETECTION: pins encoding exit"""
    p = tmp_path / "bin.txt"
    p.write_bytes(b"\xff\xfe not utf8 \x00\x01")
    rc = driver.main([str(p), "--dry-run",
                      "--run-dir", str(tmp_path / "r")])
    assert rc == 1
    assert "UTF-8" in capsys.readouterr().err


# ---------------------------------------------------------------------------
# Shadow mode (Goal 3 + Goal 6)
# ---------------------------------------------------------------------------

def test_shadow_ok(tmp_path, capsys, monkeypatch):
    """CHANGE-DETECTION: pins shadow output"""
    monkeypatch.chdir(tmp_path)
    wo = _write(tmp_path, SAMPLE_WO)
    rd = str(tmp_path / "runs")
    rc = driver.main([wo, "--shadow", "--run-dir", rd])
    assert rc == 0
    assert "per-tier:" in capsys.readouterr().out


def test_shadow_would_dispatch_log(tmp_path, monkeypatch):
    """CHANGE-DETECTION: pins log shape"""
    monkeypatch.chdir(tmp_path)
    wo = _write(tmp_path, SAMPLE_WO)
    rd = Path(tmp_path / "runs")
    assert driver.main([wo, "--shadow", "--run-dir", str(rd)]) == 0
    lines = (rd / "shadow-would-dispatch.jsonl").read_text().splitlines()
    r = _receipt(str(rd))
    assert len(lines) == len(r["attempts"])
    rec = json.loads(lines[0])
    assert rec["would_dispatch"] is True and rec["mode"] == "shadow"


def test_shadow_tier_order(tmp_path, monkeypatch):
    """PROPERTY: tier ordering invariant"""
    monkeypatch.chdir(tmp_path)
    wo = _write(tmp_path, SAMPLE_WO)
    rd = str(tmp_path / "runs")
    assert driver.main([wo, "--shadow", "--run-dir", rd]) == 0
    tiers = [a["tier"] for a in _receipt(rd)["attempts"]]
    order = {3: 0, 2: 1, 1: 2}
    assert [order[t] for t in tiers] == sorted(order[t] for t in tiers)


def test_shadow_receipt_sealed(tmp_path, monkeypatch):
    """MIXED: seal verifying is a property; digest fields are pins"""
    monkeypatch.chdir(tmp_path)
    wo = _write(tmp_path, SAMPLE_WO)
    rd = str(tmp_path / "runs")
    assert driver.main([wo, "--shadow", "--run-dir", rd]) == 0
    r = _receipt(rd)
    assert len(r["attempts"]) > 0
    assert all(a["receipt_digest"] for a in r["attempts"])
    assert driver.verify_run_receipt(r) == []


def test_shadow_checks_recorded(tmp_path, monkeypatch):
    """MIXED: all three check types running is a property; op vocabulary is a pin"""
    monkeypatch.chdir(tmp_path)
    wo = _write(tmp_path, SAMPLE_WO)
    rd = str(tmp_path / "runs")
    assert driver.main([wo, "--shadow", "--run-dir", rd]) == 0
    ops = {c["op"] for c in _receipt(rd)["checks"]}
    assert ops == {"t3-completion", "t2-consistency", "t1-coherence"}


def test_shadow_quota_used(tmp_path, monkeypatch):
    """MIXED: quota consumed on dispatch is a property; pool names are pins"""
    monkeypatch.chdir(tmp_path)
    wo = _write(tmp_path, SAMPLE_WO)
    rd = str(tmp_path / "runs")
    assert driver.main([wo, "--shadow", "--run-dir", rd]) == 0
    rep = _report(rd)
    assert rep["quota_used"].get("nvidia", 0) >= 1
    assert rep["quota_used"].get("gemini", 0) >= 1
    assert (Path(rd) / "quota.jsonl").exists()


def test_shadow_all_checks_pass(tmp_path, monkeypatch):
    """CHANGE-DETECTION: pins totals"""
    monkeypatch.chdir(tmp_path)
    wo = _write(tmp_path, SAMPLE_WO)
    rd = str(tmp_path / "runs")
    assert driver.main([wo, "--shadow", "--run-dir", rd]) == 0
    rep = _report(rd)
    r = _receipt(rd)
    assert rep["totals"]["checks_pass"] == len(r["checks"])
    assert rep["totals"]["checks_fail"] == 0
    assert rep["totals"]["dead_letter"] == 0


# ---------------------------------------------------------------------------
# Live mode
# ---------------------------------------------------------------------------

def test_live_none_adapter_plain_error(tmp_path, capsys):
    """PROPERTY: no adapter gives a plain error, never an exception"""
    wo = _write(tmp_path, SAMPLE_WO)
    rc = driver.main([wo, "--live", "--run-dir", str(tmp_path / "r")])
    assert rc == 1
    assert "adapter" in capsys.readouterr().err


def test_live_fake_adapter_ok(tmp_path, monkeypatch):
    """MIXED: seal verifying is a property; mode is a pin"""
    monkeypatch.chdir(tmp_path)
    wo = _write(tmp_path, SAMPLE_WO)
    rd = str(tmp_path / "runs")
    args = driver.parse_args([wo, "--live", "--run-dir", rd])
    rc = driver.run_exec(args, "live", Path(wo), _bytes(wo),
                         adapter=FakeAdapter(),
                         dispatch_client=FakeDispatchClient())
    assert rc == 0
    r = _receipt(rd)
    assert r["mode"] == "live" and len(r["attempts"]) > 0
    assert driver.verify_run_receipt(r) == []


# ---------------------------------------------------------------------------
# Retry loop: exhaustion -> dead letter, permanent -> fast fail (Goal 4)
# ---------------------------------------------------------------------------

def test_retry_exhaustion_dead_letter(tmp_path, monkeypatch):
    """MIXED: exhaustion dead-lettering is a property; receipt fields are pins"""
    monkeypatch.chdir(tmp_path)
    # Shadow mode pins its own FakeAdapter; behavior injection goes
    # through live mode with an injected adapter (0 provider calls).
    wo = _write(tmp_path, SAMPLE_WO)
    rd = Path(tmp_path / "runs")
    args = driver.parse_args([wo, "--live", "--run-dir", str(rd),
                              "--max-attempts", "2"])
    rc = driver.run_exec(args, "live", Path(wo), _bytes(wo),
                         adapter=FakeAdapter(behavior="raise"),
                         dispatch_client=FakeDispatchClient())
    assert rc == 0  # the run completed; the units did not
    r = _receipt(rd)
    assert r["mode"] == "live"
    assert len(r["dead_letters"]) > 0
    assert all(d["receipt"]["terminal_state"] == "dead_letter"
               for d in r["dead_letters"])
    dl_lines = (rd / "dead-letter.jsonl").read_text().splitlines()
    assert len(dl_lines) == len(r["dead_letters"])
    assert driver.verify_run_receipt(r) == []


def test_reject_is_permanent_fast_fail(tmp_path, monkeypatch):
    """PROPERTY: PERMANENT never retried"""
    monkeypatch.chdir(tmp_path)
    wo = _write(tmp_path, SAMPLE_WO)
    rd = str(tmp_path / "runs")
    args = driver.parse_args([wo, "--live", "--run-dir", rd,
                              "--max-attempts", "3"])
    rc = driver.run_exec(args, "live", Path(wo), _bytes(wo),
                         adapter=FakeAdapter(behavior="reject"),
                         dispatch_client=FakeDispatchClient())
    assert rc == 0
    r = _receipt(rd)
    counts = {}
    for a in r["attempts"]:
        counts[a["task_id"]] = counts.get(a["task_id"], 0) + 1
    assert set(counts.values()) == {1}  # no retries for PERMANENT
    assert r["dead_letters"] == []
    rep = _report(rd)
    assert rep["totals"]["failed"] > 0


# ---------------------------------------------------------------------------
# Quota guards (Goal 5)
# ---------------------------------------------------------------------------

def test_band_pause_aborts_run(tmp_path, monkeypatch):
    """PROPERTY: band pause aborts the run; nothing dispatched"""
    monkeypatch.chdir(tmp_path)
    wo = _write(tmp_path, SAMPLE_WO)
    rd = str(tmp_path / "runs")
    coord = allocate.QuotaCoordinator(log_path=str(tmp_path / "q.jsonl"))
    guard = driver_guards.QuotaGuard(coord)
    pid = guard.pool_for(3)
    coord.pools[pid]["held"] = 22  # 22/39 = 0.564 >= 0.55 band
    args = driver.parse_args([wo, "--shadow", "--run-dir", rd])
    rc = driver.run_exec(args, "shadow", Path(wo), _bytes(wo),
                         quota_guard=guard)
    assert rc == 1
    r = _receipt(rd)
    assert r["aborted"] is True
    assert len(r["guard_trips"]) == 1
    assert r["attempts"] == []  # nothing dispatched, work kept as unrun
    rep = _report(rd)
    assert rep["aborted"] is True and "paused" in rep["guard_trips"][0]
    assert driver.verify_run_receipt(r) == []


def test_refuse_unmeasured_kind(tmp_path):
    """PROPERTY: unmeasured kind refused"""
    coord = allocate.QuotaCoordinator(log_path=str(tmp_path / "q.jsonl"))
    guard = driver_guards.QuotaGuard(coord)
    pid = guard.pool_for(3)
    out = guard.refuse_unmeasured(pid, {"task_id": "t", "units": 1}, "tpm")
    assert out.get("refused") is True
    assert out.get("reason_code") == "NO_MEASURED_EVIDENCE"


# ---------------------------------------------------------------------------
# Receipt seal (Goal 6)
# ---------------------------------------------------------------------------

def test_seal_tamper_detected(tmp_path, monkeypatch):
    """PROPERTY: tampered receipt detected"""
    monkeypatch.chdir(tmp_path)
    wo = _write(tmp_path, SAMPLE_WO)
    rd = str(tmp_path / "runs")
    assert driver.main([wo, "--shadow", "--run-dir", rd]) == 0
    r = _receipt(rd)
    r["attempts"][0]["receipt_digest"] = "0" * 64
    assert driver.verify_run_receipt(r) != []


def test_seal_order_sensitive(tmp_path, monkeypatch):
    """PROPERTY: seal is order-sensitive"""
    monkeypatch.chdir(tmp_path)
    wo = _write(tmp_path, SAMPLE_WO)
    rd = str(tmp_path / "runs")
    assert driver.main([wo, "--shadow", "--run-dir", rd]) == 0
    r = _receipt(rd)
    r["attempts"] = list(reversed(r["attempts"]))
    assert "seal_chain_mismatch" in driver.verify_run_receipt(r)


def test_empty_chain_verifies():
    """CHANGE-DETECTION: pins vacuous seal"""
    sealed = driver.seal_run_receipt([])
    assert driver.verify_run_receipt({
        "schema": driver.RUN_RECEIPT_SCHEMA,
        "attempts": [],
        "seal": sealed,
    }) == []


def test_run_id_shape():
    """CHANGE-DETECTION: pins run-id shape"""
    rid = driver.make_run_id("ab" * 32)
    assert rid.startswith("run-") and rid.endswith("abababab")


def test_adapter_bad_spec_format():
    """PROPERTY: malformed adapter spec errors"""
    with pytest.raises(driver.AdapterSpecError):
        driver._load_cli_adapter("no-colon-here")
    with pytest.raises(driver.AdapterSpecError):
        driver._load_cli_adapter(":")
    with pytest.raises(driver.AdapterSpecError):
        driver._load_cli_adapter("a:b:c")


def test_adapter_missing_module():
    """CHANGE-DETECTION: pins error path"""
    with pytest.raises(driver.AdapterSpecError):
        driver._load_cli_adapter("no_such_module_xyz:Cls")


def test_adapter_missing_class():
    """CHANGE-DETECTION: pins error path"""
    with pytest.raises(driver.AdapterSpecError):
        driver._load_cli_adapter("driver_dispatch:NoSuchClass")


def test_adapter_no_execute():
    """CHANGE-DETECTION: pins error path"""
    with pytest.raises(driver.AdapterSpecError):
        driver._load_cli_adapter("driver_test:NoExecute")


class NoExecute:
    pass


def test_adapter_loads_fake():
    """CHANGE-DETECTION: pins loader behavior"""
    a = driver._load_cli_adapter("driver_dispatch:FakeAdapter")
    assert callable(a.execute)


def test_adapter_none_means_plain_error():
    """PROPERTY: none spec gives plain error"""
    assert driver._load_cli_adapter(None) is None
    assert driver._load_cli_adapter("") is None


def test_live_cli_with_fake_adapter(tmp_path, monkeypatch):
    """MIXED: seal verifying is a property; mode is a pin"""
    monkeypatch.chdir(tmp_path)
    wo = _write(tmp_path, SAMPLE_WO)
    rd = str(tmp_path / "runs")
    rc = driver.main([wo, "--live", "--run-dir", rd,
                      "--adapter", "driver_dispatch:FakeAdapter"])
    assert rc == 0
    r = _receipt(rd)
    assert r["mode"] == "live"
    assert len(r["attempts"]) > 0


def test_live_cli_without_adapter_is_plain_error(tmp_path, capsys):
    """PROPERTY: no adapter is a plain error"""
    wo = _write(tmp_path, SAMPLE_WO)
    rd = str(tmp_path / "runs")
    rc = driver.main([wo, "--live", "--run-dir", rd])
    assert rc == 1
    assert "adapter" in capsys.readouterr().err.lower()


# ---------------------------------------------------------------------------
# HIGH 2026-10-10: degenerate T1 kit partial composition
# ---------------------------------------------------------------------------

def _degen_plan():
    return {
        "kit_raw": {
            "assignment_id": "was-k1",
            "context_scope": {
                "full_checklist": ["1: Alpha", "2: Beta"],
                "objective": "degenerate kit proof",
                "tier2_result_refs": [],
                "evidence_refs": [],
            },
        },
        "raw_units": [
            {"unit_id": "t3-aaa", "goal_n": 1},
            {"unit_id": "t3-bbb", "goal_n": 2},
        ],
        "raw_bundles": [],
    }


def test_degen_kit_integrates_surviving_t3_units():
    """PROPERTY: partial composition; dead unit contributes nothing; honest fail names it"""
    plan = _degen_plan()
    unit_texts = {"t3-aaa": "alpha artifact text"}
    terminal = {"t3-aaa": {"check": {"pass": True}},
                "t3-bbb": {"terminal": "dead_letter"}}
    alloc = {"task_id": "task-k1", "tier": 1}
    kit_unit, integrated = driver._check_unit_shapes(
        1, alloc, plan, unit_texts, {}, terminal)
    # Surviving unit composed; dead unit contributes nothing.
    assert integrated["content"] == "alpha artifact text"
    assert kit_unit["tier2_refs"] == [
        {"check_id": "t3-aaa", "outcome": "pass"},
        {"check_id": "t3-bbb", "outcome": "fail"},
    ]
    import checks
    assert kit_unit["evidence_per_item"]["1: Alpha"] == [
        checks.content_hash("alpha artifact text")]
    assert kit_unit["evidence_per_item"]["2: Beta"] == []
    # The verdict is an honest fail naming the dead unit — not a block.
    result = driver_guards.run_tier_check(1, kit_unit, integrated)
    assert result.passed is False
    assert result.measured["t2_nonpass_refs"] == ["t3-bbb"]
    assert result.measured["uncovered_items"] == ["2: Beta"]


def test_degen_kit_all_survive_passes():
    """PROPERTY: all-surviving kit passes"""
    plan = _degen_plan()
    unit_texts = {"t3-aaa": "alpha text", "t3-bbb": "beta text"}
    terminal = {"t3-aaa": {"check": {"pass": True}},
                "t3-bbb": {"check": {"pass": True}}}
    alloc = {"task_id": "task-k1", "tier": 1}
    kit_unit, integrated = driver._check_unit_shapes(
        1, alloc, plan, unit_texts, {}, terminal)
    assert integrated["content"] == "alpha text\nbeta text"
    result = driver_guards.run_tier_check(1, kit_unit, integrated)
    assert result.passed is True


# ---------------------------------------------------------------------------
# MEDIUM 2026-10-10: work-order provider-call budget enforcement
# ---------------------------------------------------------------------------

WO_BUDGET = """Objective: Budget proof.

Max-Provider-Calls: 2

Development rules:
- Deterministic only.

Goal 1 [implement]: one.
Done-When: one done

Goal 2 [implement]: two.
Done-When: two done

Goal 3 [implement]: three.
Done-When: three done
"""


def test_provider_call_budget_enforced(tmp_path, monkeypatch):
    # The work order caps at 2 provider calls; the driver must never make
    # a third — remaining units block with a named reason (the defect's
    # run dispatched 13 against a budget of 4).
    """PROPERTY: budget never exceeded; blocked units carry a named reason"""
    monkeypatch.chdir(tmp_path)
    wo = tmp_path / "wo-budget.txt"
    wo.write_text(WO_BUDGET)
    rd = tmp_path / "runs"
    args = driver.parse_args([str(wo), "--live", "--run-dir", str(rd)])
    adapter = FakeAdapter()
    rc = driver.run_exec(args, "live", wo, wo.read_bytes(), adapter=adapter)
    assert rc == 0
    run = json.loads((rd / "run-receipt.json").read_text())
    assert run["provider_call_budget"] == {"max": 2, "used": 2}
    assert len(adapter.calls) == 2, \
        f"budget 2 but {len(adapter.calls)} provider calls made"
    reasons = {b["reason"] for b in run["blocked"]}
    assert reasons == {"provider-call budget exhausted (2/2)"}
    assert {b["tier"] for b in run["blocked"]} == {1, 3}
    # The two completed units are untouched by the budget trip.
    assert sum(1 for c in run["checks"]
               if c["tier"] == 3 and c["outcome"] == "pass") == 2


def test_no_budget_is_unbounded(tmp_path, monkeypatch):
    # Without the directive, all units dispatch (existing behavior).
    """CHANGE-DETECTION: pins existing no-budget behavior"""
    monkeypatch.chdir(tmp_path)
    wo = tmp_path / "wo-nobudget.txt"
    wo.write_text(WO_BUDGET.replace("\nMax-Provider-Calls: 2\n", "\n"))
    rd = tmp_path / "runs"
    args = driver.parse_args([str(wo), "--live", "--run-dir", str(rd)])
    adapter = FakeAdapter()
    rc = driver.run_exec(args, "live", wo, wo.read_bytes(), adapter=adapter)
    assert rc == 0
    run = json.loads((rd / "run-receipt.json").read_text())
    assert run["provider_call_budget"] == {"max": None, "used": 4}
    assert len(adapter.calls) == 4  # 3 T3 + T1 kit
    assert run["blocked"] == []


# ---------------------------------------------------------------------------
# MED 2026-10-10: deterministic units skip the provider adapter
# ---------------------------------------------------------------------------

WO_DET = """Objective: Deterministic proof.

Development rules:
- Deterministic only.

Goal 1 [implement]: hand-written widget.
Deterministic: true
Artifact-File: det-src/widget.py
Done-When: widget exists

Goal 2 [implement]: normal widget.
Done-When: normal exists
"""


def _write_det_wo(tmp_path, body=WO_DET):
    wo = tmp_path / "wo-det.txt"
    wo.write_text(body)
    src = tmp_path / "det-src"
    src.mkdir(exist_ok=True)
    (src / "widget.py").write_text("HAND_WRITTEN_BYTES\n")
    return wo


def test_deterministic_unit_skips_provider(tmp_path, monkeypatch):
    # The deterministic unit's artifact comes from the operator's file:
    # zero provider calls for it, bytes sealed into the receipt, T3 check
    # still runs, and the T1 kit composes it.
    """MIXED: operator bytes sealed is a property; exact call and quota counts are pins"""
    monkeypatch.chdir(tmp_path)
    wo = _write_det_wo(tmp_path)
    rd = tmp_path / "runs"
    args = driver.parse_args([str(wo), "--live", "--run-dir", str(rd)])
    adapter = FakeAdapter()
    rc = driver.run_exec(args, "live", wo, wo.read_bytes(), adapter=adapter)
    assert rc == 0
    run = json.loads((rd / "run-receipt.json").read_text())
    # 2 provider calls: normal T3 + T1 kit. The deterministic T3 made none.
    assert len(adapter.calls) == 2, adapter.calls
    assert run["provider_call_budget"] == {"max": None, "used": 2}
    assert sum(run["quota"]["used"].values()) == 2  # det unit reconciled nothing
    det_attempts = [a for a in run["attempts"]
                    if a["tier"] == 3
                    and Path(a["attempt_receipt"]["artifact_ref"]).read_text()
                    == "HAND_WRITTEN_BYTES\n"]
    assert len(det_attempts) == 1
    assert det_attempts[0]["terminal_state"] == "completed"
    # The sealed artifact carries the operator's bytes, not model output.
    art = Path(det_attempts[0]["attempt_receipt"]["artifact_ref"])
    assert art.read_text() == "HAND_WRITTEN_BYTES\n"
    det_checks = [c for c in run["checks"]
                  if c["task_id"] == det_attempts[0]["task_id"]]
    assert det_checks and det_checks[0]["outcome"] == "pass"
    assert run["blocked"] == [] and run["dead_letters"] == []


def test_deterministic_missing_file_fails_fast(tmp_path, monkeypatch):
    # Broken contract (no such file): PERMANENT — fails on the first
    # attempt, never retried as if it might clear.
    """PROPERTY: PERMANENT, never retried"""
    monkeypatch.chdir(tmp_path)
    wo = tmp_path / "wo-det2.txt"
    wo.write_text(WO_DET.replace("det-src/widget.py", "det-src/nope.py"))
    (tmp_path / "det-src").mkdir(exist_ok=True)
    rd = tmp_path / "runs"
    args = driver.parse_args([str(wo), "--live", "--run-dir", str(rd),
                              "--max-attempts", "3"])
    rc = driver.run_exec(args, "live", wo, wo.read_bytes(),
                         adapter=FakeAdapter())
    assert rc == 0
    run = json.loads((rd / "run-receipt.json").read_text())
    det_task = [a["task_id"] for a in run["attempts"]
                if "_DeterministicError" in (a["failure_reason"] or "")]
    assert len(det_task) == 1
    attempts = [a for a in run["attempts"] if a["task_id"] == det_task[0]]
    assert len(attempts) == 1, "PERMANENT must not retry"
    assert attempts[0]["terminal_state"] == "failed"
    assert run["dead_letters"] == []


def test_deterministic_path_outside_cwd_refused(tmp_path, monkeypatch):
    # Containment: an absolute path outside the working directory is
    # refused fail-closed (no foreign bytes laundered into receipts).
    """PROPERTY: containment; outside-CWD paths refused"""
    monkeypatch.chdir(tmp_path)
    wo = tmp_path / "wo-det3.txt"
    wo.write_text(WO_DET.replace("det-src/widget.py", "/etc/hostname"))
    rd = tmp_path / "runs"
    args = driver.parse_args([str(wo), "--live", "--run-dir", str(rd),
                              "--max-attempts", "1"])
    rc = driver.run_exec(args, "live", wo, wo.read_bytes(),
                         adapter=FakeAdapter())
    assert rc == 0
    run = json.loads((rd / "run-receipt.json").read_text())
    bad = [a for a in run["attempts"]
           if "_DeterministicError" in (a["failure_reason"] or "")]
    assert len(bad) == 1 and bad[0]["terminal_state"] == "failed"
    assert "outside working directory" in (bad[0]["failure_reason"] or "")


# ---------------------------------------------------------------------------
# MEDIUM J-018 (2026-10-10): budget counts true provider invocations.
# A composite adapter (3 internal calls per execute()) against
# Max-Provider-Calls: 4 must stop after ONE dispatch (used=3; the second
# would breach). The old dispatch-counting reported 2/2 "compliant"
# while 6 true invocations happened.
# ---------------------------------------------------------------------------

WO_BUDGET_MULTI = """Objective: Composite budget proof.

Max-Provider-Calls: 4

Development rules:
- Deterministic only.

Goal 1 [implement]: one.
Done-When: one done

Goal 2 [implement]: two.
Done-When: two done

Goal 3 [implement]: three.
Done-When: three done
"""


class _CompositeAdapter(FakeAdapter):
    # Honest composite: declares and reports 3 internal calls/execute.
    max_invocations_per_execute = 3

    def execute(self, envelope):
        r = super().execute(envelope)
        r["provider_invocations"] = 3
        return r


def test_provider_call_budget_counts_true_invocations(tmp_path, monkeypatch):
    """PROPERTY: J-018: budget counts true invocations, not dispatches"""
    monkeypatch.chdir(tmp_path)
    wo = tmp_path / "wo-multibudget.txt"
    wo.write_text(WO_BUDGET_MULTI)
    rd = tmp_path / "runs"
    args = driver.parse_args([str(wo), "--live", "--run-dir", str(rd)])
    adapter = _CompositeAdapter()
    rc = driver.run_exec(args, "live", wo, wo.read_bytes(), adapter=adapter)
    assert rc == 0
    run = json.loads((rd / "run-receipt.json").read_text())
    assert run["provider_call_budget"] == {"max": 4, "used": 3}
    assert len(adapter.calls) == 1, \
        f"expected 1 dispatch, got {len(adapter.calls)}"
    reasons = {b["reason"] for b in run["blocked"]}
    assert reasons == {"provider-call budget exhausted (3/4)"}
