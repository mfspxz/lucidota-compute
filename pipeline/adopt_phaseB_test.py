"""Adoption sprint 2026-10-10, Phase B: driver.py wiring.

B1: signature_scheme in the canonical receipt + auto-emit of the
    in-toto/SLSA export at seal (_write_run_files).
B2: deterministic-unit content-addressed cache hook in
    _DeterministicFileAdapter.
B3: severity gate wiring -- warn returns {"action": "warn"} from
    driver_guards.handle_check (no dead-letter).
B4: mixed_script_spans wired into the work-order scan as a warn
    annotation (non-blocking).
"""

import json
import os
from pathlib import Path

import pytest

import driver
import driver_guards
from checks import CheckResult


# -- B1: receipt envelope ------------------------------------------------

def _mini_receipt():
    return driver._build_run_receipt(
        run_id="r", work_order_id="w", work_order_sha256="s", mode="live",
        provider=None, plan={}, attempts=[], checks=[], dead_letters=[],
        blocked=[], guard_trips=[], quota_used={},
        started_at="t0", finished_at="t1", wall_seconds=0.0, aborted=False)


def test_build_receipt_carries_signature_scheme():
    """CHANGE-DETECTION: pins the signature_scheme receipt field."""
    receipt = _mini_receipt()
    assert receipt["signature_scheme"] == "ed25519"
    assert receipt["schema"] == driver.RUN_RECEIPT_SCHEMA


def test_write_run_files_emits_intoto_export(tmp_path):
    """MIXED: the seal auto-emits the export (PROPERTY); exact in-toto/SLSA
    URIs pinned (CHANGE-DETECTION). The sealed receipt is unchanged."""
    receipt = _mini_receipt()
    report = driver._build_report(receipt, tmp_path)
    driver._write_run_files(tmp_path, receipt, report)
    assert (tmp_path / "run-receipt.json").is_file()
    assert (tmp_path / "report.json").is_file()
    export_path = tmp_path / "run-receipt.intoto.json"
    assert export_path.is_file()
    stmt = json.loads(export_path.read_text())
    assert stmt["_type"] == "https://in-toto.io/Statement/v1"
    assert stmt["predicateType"] == "https://slsa.dev/provenance/v1"
    params = stmt["predicate"]["buildDefinition"]["internalParameters"]
    assert params["signatureScheme"] == "ed25519"
    # sealed receipt itself is unchanged by the export
    assert json.loads((tmp_path / "run-receipt.json").read_text()) == receipt


def test_write_run_files_refuses_symlink_export(tmp_path):
    """PROPERTY: run-dir writes never follow a symlinked export path."""
    receipt = _mini_receipt()
    report = driver._build_report(receipt, tmp_path)
    link = tmp_path / "run-receipt.intoto.json"
    link.symlink_to(tmp_path / "report.json")
    with pytest.raises(driver.RunDirError):
        driver._write_run_files(tmp_path, receipt, report)


def test_verify_receipt_accepts_new_field():
    """CHANGE-DETECTION: pins receipt-schema forward compatibility."""
    violations = driver.verify_run_receipt(_mini_receipt())
    assert "schema_mismatch" not in violations


# -- B2: deterministic-unit cache ----------------------------------------

def _adapter(tmp_path, name="artifact.txt", text="hello world",
             goal="goal text", code_ref="coderef"):
    p = tmp_path / name
    p.write_text(text, encoding="utf-8")
    return driver._DeterministicFileAdapter(
        name, goal_text=goal, code_ref_digest=code_ref), p


def test_det_adapter_cache_miss_then_hit(tmp_path, monkeypatch):
    """CHANGE-DETECTION: pins the cache miss-then-hit behavior."""
    monkeypatch.setenv("PIPELINE_ARTIFACT_CACHE", str(tmp_path / "cache"))
    monkeypatch.chdir(tmp_path)
    ad, _ = _adapter(tmp_path)
    r1 = ad.execute({})
    assert r1["cache_hit"] is False
    assert r1["artifact_text"] == "hello world"
    r2 = ad.execute({})
    assert r2["cache_hit"] is True
    assert r2["artifact_text"] == "hello world"


def test_det_adapter_changed_file_misses(tmp_path, monkeypatch):
    """PROPERTY: a changed file never serves a stale cache entry."""
    monkeypatch.setenv("PIPELINE_ARTIFACT_CACHE", str(tmp_path / "cache"))
    monkeypatch.chdir(tmp_path)
    ad, p = _adapter(tmp_path)
    assert ad.execute({})["cache_hit"] is False
    assert ad.execute({})["cache_hit"] is True
    p.write_text("changed content here", encoding="utf-8")
    r3 = ad.execute({})
    assert r3["cache_hit"] is False  # changed file = different key
    assert r3["artifact_text"] == "changed content here"


def test_det_adapter_backward_compat_ctor(tmp_path, monkeypatch):
    """CHANGE-DETECTION: pins the legacy constructor call shape."""
    # old call shape (positional only) still works
    monkeypatch.setenv("PIPELINE_ARTIFACT_CACHE", str(tmp_path / "cache"))
    monkeypatch.chdir(tmp_path)
    p = tmp_path / "a.txt"
    p.write_text("x" * 20, encoding="utf-8")
    ad = driver._DeterministicFileAdapter("a.txt")
    assert ad.execute({})["artifact_text"] == "x" * 20


# -- B3: severity gate ---------------------------------------------------

def _mk_result(severity):
    return CheckResult(task_id="t-9", tier=3, op="compare",
                       passed=False, severity=severity)


def test_handle_check_warn_action(tmp_path):
    """PROPERTY: a warn never dead-letters."""
    loop = driver_guards.RetryLoop(
        max_attempts=2, dead_letter_path=tmp_path / "dl.jsonl")
    out = loop.handle_check("t-9", 3, 1, _mk_result("warn"))
    assert out["action"] == "warn"
    assert out["check"]["severity"] == "warn"
    # no dead letter written for a warn
    assert not (tmp_path / "dl.jsonl").exists()


def test_handle_check_fail_still_dead_letters(tmp_path):
    """PROPERTY: fail still dead-letters (warn path cannot swallow it)."""
    loop = driver_guards.RetryLoop(
        max_attempts=1, dead_letter_path=tmp_path / "dl.jsonl")
    out = loop.handle_check("t-9", 3, 1, _mk_result("fail"))
    assert out["action"] != "warn"
    assert out["action"] == "dead_letter"


def test_handle_check_unknown_unaffected(tmp_path):
    """PROPERTY: unknown stays retryable; it is never downgraded to warn."""
    loop = driver_guards.RetryLoop(
        max_attempts=1, dead_letter_path=tmp_path / "dl.jsonl")
    res = CheckResult(task_id="t-9", tier=3, op="compare",
                      passed=None, severity="warn")
    out = loop.handle_check("t-9", 3, 1, res)
    # unknown stays retryable -> dead-letter path, never warn
    assert out["action"] == "dead_letter"


# -- B4: mixed-script scan ------------------------------------------------

def test_scan_mixed_script_flags_homoglyph():
    """PROPERTY: a mixed-script token is flagged."""
    pw = {"goals": [{"n": 1, "title": "pay with p\u0430ypal now",
                     "body": ""}]}
    warnings = driver._scan_mixed_script_spans(pw)
    assert len(warnings) == 1
    assert "CYRILLIC" in warnings[0] and "LATIN" in warnings[0]


def test_scan_mixed_script_clean_multilingual():
    """PROPERTY: clean multilingual text is never flagged."""
    pw = {"goals": [{"n": 1, "title": "hello world",
                     "body": "bonjour monde \u4f60\u597d\u4e16\u754c"}]}
    assert driver._scan_mixed_script_spans(pw) == []


def test_scan_mixed_script_clean_ascii():
    """PROPERTY: clean ASCII text is never flagged."""
    pw = {"goals": [{"n": 2, "title": "write the report",
                     "body": "summarize quarterly results"}]}
    assert driver._scan_mixed_script_spans(pw) == []
