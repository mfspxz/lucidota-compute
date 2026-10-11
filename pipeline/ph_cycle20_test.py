# Cycle 20: composition gate enforcement (MEDIUM wave10).
#
# The batch-5 composition gate was enforced at exactly one step: the
# run still exited 0 and report.json omitted composition entirely, so
# any consumer reading the exit code or the report treated a broken
# composition as clean ("tripwire without a consumer", same class as
# J-022). A failed composition now fails the run: composition_failed
# is sealed at receipt top level, surfaced in report.json, and forces
# a non-zero exit. The app does not compose -- shipping it green would
# be a lie.

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import driver
from driver_dispatch import FakeAdapter, FakeDispatchClient

WO_COMP = """Objective: Prove the composition gate.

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

# beta imports helper_b, which no sibling defines, while alpha defines
# helper_a (partial interface) -> composition drift -> verdict "fail".
BETA_BAD_PY = ("# write module beta\n"
               "from alpha import helper_a, helper_b\n"
               "\n"
               "def use_beta():\n"
               "    return helper_a()\n")

# beta imports only what alpha defines -> verdict "pass".
BETA_GOOD_PY = ("# write module beta\n"
                "from alpha import helper_a\n"
                "\n"
                "def use_beta():\n"
                "    return helper_a()\n")


def _run(tmp_path, monkeypatch, beta_src):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "alpha.py").write_text(ALPHA_PY, encoding="utf-8")
    (tmp_path / "beta.py").write_text(beta_src, encoding="utf-8")
    wo = tmp_path / "wo.txt"
    wo.write_text(WO_COMP, encoding="utf-8")
    rd = tmp_path / "runs"
    args = driver.parse_args([str(wo), "--live", "--run-dir", str(rd)])
    adapter = FakeAdapter(text_fn=lambda env: "synthetic t1 kit text")
    rc = driver.run_exec(args, "live", wo, wo.read_bytes(), adapter=adapter,
                         dispatch_client=FakeDispatchClient(),
                         sleep_fn=lambda s: None)
    receipt = json.loads((rd / "run-receipt.json").read_text(
        encoding="utf-8"))
    report = json.loads((rd / "report.json").read_text(encoding="utf-8"))
    return rc, receipt, report


def test_comp_fail_seals_failed(tmp_path, monkeypatch):
    """MIXED: fail sealed is a property; exact receipt keys are pins"""
    rc, receipt, _ = _run(tmp_path, monkeypatch, BETA_BAD_PY)
    assert receipt["composition"]["verdict"] == "fail"
    assert receipt["composition_gate"] == "fail"
    assert receipt["composition_failed"] is True


def test_comp_fail_exits_nonzero(tmp_path, monkeypatch):
    """PROPERTY: broken composition fails the run"""
    rc, receipt, _ = _run(tmp_path, monkeypatch, BETA_BAD_PY)
    assert rc == driver.EXIT_RUN_FAILED, \
        "broken composition must fail the run, not exit 0"


def test_comp_fail_in_report(tmp_path, monkeypatch):
    """MIXED: fail surfaced in report is a property; exact report shape is a pin"""
    _, _, report = _run(tmp_path, monkeypatch, BETA_BAD_PY)
    comp = report["composition"]
    assert comp["verdict"] == "fail"
    assert comp["failed"] is True
    assert comp["gate"] == "fail"
    assert "helper_b" in comp["missing"]


def test_comp_fail_blocks_materialize(tmp_path, monkeypatch):
    """PROPERTY: no materialize on fail"""
    _, receipt, _ = _run(tmp_path, monkeypatch, BETA_BAD_PY)
    assert receipt["materialized"]["copied"] == []
    assert not (tmp_path / "out").exists()


def test_comp_pass_exits_zero(tmp_path, monkeypatch):
    """CHANGE-DETECTION: control pin"""
    rc, receipt, report = _run(tmp_path, monkeypatch, BETA_GOOD_PY)
    assert rc == driver.EXIT_OK
    assert receipt["composition"]["verdict"] == "pass"
    assert receipt["composition_failed"] is False
    assert report["composition"]["verdict"] == "pass"
    assert report["composition"]["failed"] is False


def test_format_report_shows_comp(tmp_path, monkeypatch):
    """CHANGE-DETECTION: pins report format"""
    _, _, report = _run(tmp_path, monkeypatch, BETA_BAD_PY)
    text = driver.format_report(report)
    assert "composition: verdict=fail" in text
    assert "COMPOSITION FAILED" in text
