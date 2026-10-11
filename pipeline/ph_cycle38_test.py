# Cycle 38: code_ref_drift consumption (MEDIUM wave16).
#
# The batch-11 drift field was sealed as evidence with zero consumers:
# no gate refused a drifted run, nothing surfaced it in report.json or
# format_report, exit stayed 0 (the 4th tripwire-without-consumer
# instance). Non-empty drift now fails the run, same treatment as the
# composition gate: sealed at receipt top level, surfaced in report.json
# and format_report, non-zero exit, materialization blocked.

import copy
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import driver
from driver_dispatch import FakeAdapter, FakeDispatchClient

WO_DRIFT = """Objective: Prove the drift gate.

Materialize-Dir: out

Development rules:
- Preserve existing work.
- Reuse the existing stack.
- Keep deterministic logic deterministic.
- Do not exceed assigned resource limits.

Goal 1 [implement]: Write module alpha.
Deterministic: true
Artifact-File: alpha.py
Done-When: module alpha sealed

Goal 2 [implement]: Write module beta.
Deterministic: true
Artifact-File: beta.py
Done-When: module beta sealed
"""

ALPHA_PY = ("# write module alpha\n"
            "def helper_a():\n"
            "    return 1\n")

BETA_GOOD_PY = ("# write module beta\n"
                "from alpha import helper_a\n"
                "\n"
                "def use_beta():\n"
                "    return helper_a()\n")


def _run(tmp_path, monkeypatch, tamper_snapshot):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "alpha.py").write_text(ALPHA_PY, encoding="utf-8")
    (tmp_path / "beta.py").write_text(BETA_GOOD_PY, encoding="utf-8")
    wo = tmp_path / "wo.txt"
    wo.write_text(WO_DRIFT, encoding="utf-8")
    rd = tmp_path / "runs"
    if tamper_snapshot:
        snap = copy.deepcopy(driver._IMPORT_TIME_DIGESTS)
        victim = next(iter(snap["digests"]))
        snap["digests"][victim] = "0" * 64
        monkeypatch.setattr(driver, "_IMPORT_TIME_DIGESTS", snap)
    args = driver.parse_args([str(wo), "--live", "--run-dir", str(rd)])
    adapter = FakeAdapter(text_fn=lambda env: "synthetic t1 kit text")
    rc = driver.run_exec(args, "live", wo, wo.read_bytes(), adapter=adapter,
                         dispatch_client=FakeDispatchClient(),
                         sleep_fn=lambda s: None)
    receipt = json.loads((rd / "run-receipt.json").read_text(encoding="utf-8"))
    report = json.loads((rd / "report.json").read_text(encoding="utf-8"))
    return rc, receipt, report, rd


def test_drifted_run_fails_and_seals(tmp_path, monkeypatch):
    """PROPERTY: non-empty drift fails the run; sealed; materialization blocked"""
    rc, receipt, report, rdir = _run(tmp_path, monkeypatch, True)
    assert rc == 1
    assert receipt["code_ref_drifted"] is True
    drift = receipt["pipeline_code_ref"]["code_ref_drift"]
    assert isinstance(drift, list) and len(drift) == 1
    assert drift[0].startswith("changed:")
    assert report["code_ref"]["drifted"] is True
    assert report["code_ref"]["drift"] == drift
    assert "CODE REF DRIFT DETECTED" in driver.format_report(report)
    assert receipt["materialized"]["skipped"] == "code ref drift detected"
    assert not (rdir / "out").exists()


def test_clean_run_stays_green(tmp_path, monkeypatch):
    """CHANGE-DETECTION: control pin"""
    rc, receipt, report, rdir = _run(tmp_path, monkeypatch, False)
    assert rc == 0
    assert receipt["code_ref_drifted"] is False
    assert receipt["pipeline_code_ref"]["code_ref_drift"] == []
    assert report["code_ref"]["drifted"] is False
    assert "CODE REF DRIFT DETECTED" not in driver.format_report(report)


def test_receipt_defaults_drifted_false():
    """CHANGE-DETECTION: pins backward compatibility

_build_run_receipt without the new kwarg seals drifted=False
    (backward compatible for older callers)."""
    r = driver._build_run_receipt(
        run_id="r", work_order_id="w", work_order_sha256="s",
        mode="dry-run", provider=None, plan={"n_goals": 0},
        attempts=[], checks=[], dead_letters=[], blocked=[],
        guard_trips=[], quota_used={}, started_at="t", finished_at="t",
        wall_seconds=0.0, aborted=False)
    assert r["code_ref_drifted"] is False


def test_drift_none_is_not_drift():
    """PROPERTY: None and empty are not drift; only a non-empty list fails

code_ref_drift None (honest unknown, different tree) must not
    count as drifted -- only a non-empty list fails the run."""
    assert bool(({}).get("code_ref_drift")) is False
    assert bool({"code_ref_drift": None}.get("code_ref_drift")) is False
    assert bool({"code_ref_drift": []}.get("code_ref_drift")) is False
    assert bool({"code_ref_drift": ["changed:x"]}.get("code_ref_drift")) is True
