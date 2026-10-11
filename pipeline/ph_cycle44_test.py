# Cycle 44: dry-run drift parity (MEDIUM wave18).
#
# run_dry_run sealed top-level code_ref_drifted:false (the
# _build_run_receipt default) while the sealed pipeline_code_ref
# detail listed real drift -- an internally contradictory sealed
# attestation, obtainable with zero provider calls. Dry-run now
# evaluates drift exactly like run_exec (same expression, same gate):
# non-empty drift fails the run and surfaces in receipt + report.
# The invariant pinned here: the top-level boolean NEVER contradicts
# the sealed detail.

import copy
import json
from pathlib import Path

import pytest

import driver

WO = """Objective: Prove the dry-run drift gate.

Development rules:
- Production code only.

Goal 1 [implement]: Write module alpha.
Done-When: module alpha sealed
"""


def _run(workdir, monkeypatch, tamper_snapshot):
    monkeypatch.chdir(workdir)
    wo = workdir / "wo.txt"
    wo.write_text(WO, encoding="utf-8")
    rd = workdir / "runs"
    if tamper_snapshot:
        snap = copy.deepcopy(driver._IMPORT_TIME_DIGESTS)
        victim = next(iter(snap["digests"]))
        snap["digests"][victim] = "0" * 64
        monkeypatch.setattr(driver, "_IMPORT_TIME_DIGESTS", snap)
    args = driver.parse_args([str(wo), "--dry-run", "--run-dir", str(rd)])
    rc = driver.run_dry_run(args, wo, wo.read_bytes())
    # --run-dir IS the run dir (receipts land directly inside it).
    receipt = json.loads((rd / "run-receipt.json").read_text(encoding="utf-8"))
    report = json.loads((rd / "report.json").read_text(encoding="utf-8"))
    return rc, receipt, report


def test_drifted_dry_run_fails_and_seals_consistently(tmp_path, monkeypatch):
    """PROPERTY: drifted dry-run fails; top-level never contradicts detail; receipt verifies"""
    rc, receipt, report = _run(tmp_path, monkeypatch, True)
    assert rc == 1
    assert receipt["mode"] == "dry-run"
    assert receipt["code_ref_drifted"] is True
    drift = receipt["pipeline_code_ref"]["code_ref_drift"]
    assert isinstance(drift, list) and len(drift) == 1
    assert drift[0].startswith("changed:")
    # The wave-18 contradiction is gone: top-level agrees with detail.
    assert receipt["code_ref_drifted"] == bool(drift)
    assert report["code_ref"]["drifted"] is True
    assert report["code_ref"]["drift"] == drift
    assert "CODE REF DRIFT DETECTED" in driver.format_report(report)
    # The sealed receipt still verifies (chain intact on a failed run).
    assert driver.verify_run_receipt(receipt) == []


def test_clean_dry_run_stays_green(tmp_path, monkeypatch):
    """CHANGE-DETECTION: control pin"""
    rc, receipt, report = _run(tmp_path, monkeypatch, False)
    assert rc == 0
    assert receipt["code_ref_drifted"] is False
    assert receipt["pipeline_code_ref"]["code_ref_drift"] == []
    assert receipt["code_ref_drifted"] == bool(
        receipt["pipeline_code_ref"]["code_ref_drift"])
    assert report["code_ref"]["drifted"] is False
    assert "CODE REF DRIFT DETECTED" not in driver.format_report(report)
    assert driver.verify_run_receipt(receipt) == []


def test_top_level_never_contradicts_detail(tmp_path, monkeypatch):
    """PROPERTY: the consistency invariant itself

Parametric over drift states: the sealed top-level boolean must
    always equal bool(detail list). None (honest unknown) is not drift."""
    for i, tamper in enumerate((False, True)):
        sub = tmp_path / f"iter{i}"
        sub.mkdir()
        rc, receipt, _report = _run(sub, monkeypatch, tamper)
        detail = receipt["pipeline_code_ref"]["code_ref_drift"]
        assert receipt["code_ref_drifted"] == bool(detail), (
            f"tamper={tamper}: top-level {receipt['code_ref_drifted']} "
            f"contradicts detail {detail}"
        )
        assert (rc == 1) == bool(detail)
