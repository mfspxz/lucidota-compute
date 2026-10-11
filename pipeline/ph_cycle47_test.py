"""PH cycle 47: T3 code/prose gaming defenses + J-021 label surfacing
(wave19 MEDIUMs).

T3 (checks.py):
  (a) For code-shaped artifacts, prose keyword matching runs against
      code-line identifier-stripped text: `fn funding(){}` can no longer
      satisfy the prose goal "Write a paragraph about adult education
      funding" via bare substrings. Prose lines in mixed artifacts are
      left intact.
  (b) Fallback hits count only identifiers >= 4 chars (3-char stuffing
      like `fn lib(){}`/`fn src(){}` no longer passes with zero prose
      overlap), and the artifact must show a >= 4-char identifier
      OUTSIDE the goal's vocabulary (pure echo like
      `fn jurisdiction(){}` x N fails).
  (c) _goal_is_code tightened: file extension, or >= 2 distinct code
      words, or one code word + a creation-frame verb. "Describe the
      teaching method" is prose; "Write a function to sort a list" is
      code.

J-021 (driver.py): verification_basis="consistency-only" promoted to a
report-level t1_verification section in _build_report and a line in
format_report, so report.json/report.txt never show a bare "T1 pass".
"""

import sys
from pathlib import Path

import pytest

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE))

from checks import (  # noqa: E402
    check_t3_completion,
    check_t1_coherence,
    _goal_is_code,
    _looks_like_code,
    _strip_code_line_identifiers,
)
from driver import (  # noqa: E402
    _build_report,
    format_report,
    _t3_goal_keywords,
    _t3_goal_identifiers,
)


def _alloc(title, body):
    return {"assignment": {"inputs": {"title": title, "body": body}}}


def _t3_unit(title, body, min_hits=2):
    alloc = _alloc(title, body)
    goal_text = f"{title}\n{body}"
    return {
        "task_id": "t3-probe", "item_id": "u1", "tier": 3,
        "goal_text": goal_text,
        "completion_condition": {
            "min_chars": 16,
            "required_keywords": _t3_goal_keywords(alloc),
            "min_keyword_hits": min_hits,
            "code_identifiers": _t3_goal_identifiers(alloc),
        },
    }


def _artifact(content):
    return {"task_id": "t3-probe", "item_id": "u1", "content": content}


CODE_TITLE = "Implement jurisdiction privacy module"
CODE_BODY = ("Build the jurisdiction privacy module in src/lib.rs with "
             "adult platform legal compliance.")


# -- (c) classifier ----------------------------------------------------------

def test_goal_is_code_file_extension():
    """PROPERTY: file extension classifies a goal as code"""
    assert _goal_is_code("Write backend/src/lib.rs now.") is True
    assert _goal_is_code("Fix the bug in app.py today.") is True


def test_goal_is_code_two_signals():
    """PROPERTY: two code signals classify a goal as code"""
    assert _goal_is_code(
        "Refactor the module and package layout.") is True


def test_goal_is_code_creation_frame():
    """PROPERTY: creation-frame verb + code word classifies a goal as code"""
    assert _goal_is_code("Write a function to sort a list.") is True
    assert _goal_is_code("Implement the method for caching.") is True
    assert _goal_is_code("Create a class for users.") is True


def test_goal_is_code_prose_stays_prose():
    """PROPERTY: prose goals are never classified as code"""
    assert _goal_is_code(
        "Describe the teaching method used in the classroom.") is False
    assert _goal_is_code("The class discussed the topic.") is False
    assert _goal_is_code(
        "Explain the function of the liver.") is False
    assert _goal_is_code(
        "Write a paragraph about adult education funding.") is False


# -- (a) prose suppression for code-shaped artifacts --------------------------

def test_strip_code_line_identifiers():
    """PROPERTY: code-line identifiers are stripped before prose matching"""
    out = _strip_code_line_identifiers(
        "fn funding() {}\nfn paragraph() {}\n")
    assert "funding" not in out
    assert "paragraph" not in out


def test_prose_lines_survive_in_mixed_artifact():
    """PROPERTY: prose lines in mixed artifacts are left intact"""
    out = _strip_code_line_identifiers(
        "Here is the funding analysis.\nfn funding() {}\n")
    assert "funding analysis" in out


def test_stuffed_code_fails_prose_goal():
    """MIXED: stuffed code fails a prose goal; prose_suppressed_for_code flag pins the mechanism"""
    res = check_t3_completion(
        _t3_unit("Write a paragraph about adult education funding.", ""),
        _artifact("fn funding() {}\nfn paragraph() {}\nfn education() {}\n"))
    assert res.passed is False
    assert res.measured["prose_suppressed_for_code"] is True


# -- (b) strengthened fallback -------------------------------------------------

def test_identifier_stuffed_garbage_fails():
    """MIXED: pure identifier echo fails; code_identifier_hits keys pin the fallback shape"""
    res = check_t3_completion(
        _t3_unit(CODE_TITLE, CODE_BODY),
        _artifact("fn jurisdiction() {}\nfn privacy() {}\nfn adult() {}\n"))
    assert res.passed is False
    cid = res.measured.get("code_identifier_hits") or {}
    assert cid.get("pass") is False
    assert not cid.get("non_echo_ok")


def test_short_identifier_stuffing_fails():
    """PROPERTY: sub-4-char identifier stuffing fails"""
    res = check_t3_completion(
        _t3_unit("Describe the teaching method for the web app.",
                 "Explain the approach for adult education."),
        _artifact("fn web() {}\nfn app() {}\nfn api() {}\n"))
    assert res.passed is False


def test_misclassified_goal_stuffing_fails():
    """PROPERTY: stuffing fails even when the goal is prose-shaped"""
    res = check_t3_completion(
        _t3_unit("Teaching approach",
                 "Describe the teaching method used in the classroom for "
                 "adult education programs."),
        _artifact("fn method() {}\nfn teaching() {}\nfn classroom() {}\n"))
    assert res.passed is False


def test_real_code_still_passes():
    """PROPERTY: real code still passes a code goal"""
    code = (
        "//! jurisdiction privacy module: consent-governed enforcement.\n"
        "use std::collections::HashMap;\n"
        "\n"
        "pub struct PrivacyConfig {\n"
        "    pub jurisdiction: String,\n"
        "    pub retention_days: u32,\n"
        "}\n"
        "\n"
        "impl PrivacyConfig {\n"
        "    pub fn new(jurisdiction: &str) -> Self {\n"
        "        Self { jurisdiction: jurisdiction.to_string(),\n"
        "               retention_days: 30 }\n"
        "    }\n"
        "    pub fn is_compliant(&self, adult: bool) -> bool {\n"
        "        adult && self.retention_days > 0\n"
        "    }\n"
        "}\n")
    assert _looks_like_code(code) is True
    res = check_t3_completion(_t3_unit(CODE_TITLE, CODE_BODY),
                             _artifact(code))
    assert res.passed is True


def test_real_code_passes_via_fallback_without_prose():
    # No comments, no prose lines: every line carries code signals, so
    # the prose layer sees nothing and the identifier fallback decides.
    # This is the fallback's designed path (cycle 41's raison d'etre).
    """MIXED: identifier fallback is the designed path for prosaic code; measured keys pin it"""
    code = (
        "fn validate_jurisdiction(input: &str) -> bool {\n"
        "    let privacy = check(input);\n"
        "    privacy && validate_module(input);\n"
        "}\n")
    assert _looks_like_code(code) is True
    res = check_t3_completion(_t3_unit(CODE_TITLE, CODE_BODY),
                             _artifact(code))
    assert res.passed is True
    assert res.measured["keyword_hits"]["code_fallback"] is True
    cid = res.measured.get("code_identifier_hits") or {}
    assert cid.get("non_echo_ok") is True


def test_unstuffed_garbage_still_fails():
    """PROPERTY: unrelated identifiers fail"""
    res = check_t3_completion(
        _t3_unit(CODE_TITLE, CODE_BODY),
        _artifact("fn garbage() {}\nfn nothing() {}\nfn empty() {}\n"))
    assert res.passed is False


def test_prose_goal_code_artifact_mismatch_still_fails():
    """MIXED: prose goal + code artifact fails; code_fallback False pins the layer decision"""
    res = check_t3_completion(
        _t3_unit("Write an essay on privacy.",
                 "Discuss jurisdiction, consent, and data minimization."),
        _artifact("fn essay() {\n    let x = 1;\n}\n"))
    assert res.passed is False
    assert res.measured["keyword_hits"]["code_fallback"] is False


# -- J-021 label surfacing ----------------------------------------------------

def _t1_receipt():
    kit = {
        "task_id": "t1-fab",
        "tier2_refs": [{"check_id": "t2-a", "outcome": "pass"},
                       {"check_id": "t2-b", "outcome": "pass"}],
        "checklist": ["1: deliver widget count",
                      "2: deliver defect count"],
        "evidence_per_item": {
            "1: deliver widget count": ["att-fabricated0001"],
            "2: deliver defect count": ["att-fabricated0002"]},
        "acceptance": {"comparisons": [
            {"kind": "agree", "keys": ["widget_count"]}]},
    }
    res = check_t1_coherence(
        kit, {"content": "widget_count=987654321",
              "widget_count": 987654321})
    assert res.passed is True
    assert res.measured["verification_basis"] == "consistency-only"
    entry = {"task_id": "t1-fab", "tier": 1, "op": "t1-coherence",
             "outcome": "pass",
             "evidence_refs": list(res.evidence_refs or []),
             "measured": dict(res.measured or {})}
    return {"run_id": "run-x", "mode": "live",
            "work_order_sha256": "x" * 64, "wall_seconds": 1.0,
            "aborted": False, "plan": {"allocations": 1}, "attempts": [],
            "checks": [entry], "dead_letters": [], "blocked": [],
            "guard_trips": [], "quota": {"used": {}}}


def test_t1_verification_in_report_json():
    """MIXED: consistency-only basis is surfaced in report.json; section shape is pinned"""
    import json
    report = _build_report(_t1_receipt(), Path("/tmp/ph47"))
    assert "consistency-only" in json.dumps(report)
    t1v = report["t1_verification"]
    assert t1v["t1_checks"] == 1
    assert t1v["verification_bases"] == ["consistency-only"]


def test_t1_verification_in_report_txt():
    """MIXED: consistency-only basis is surfaced in report text; label line is pinned"""
    human = format_report(_build_report(_t1_receipt(), Path("/tmp/ph47")))
    assert "consistency-only" in human
    assert "t1_verification:" in human


def test_t1_verification_absent_without_t1_checks():
    """MIXED: no t1 checks means zero-count section and no text line"""
    import json
    receipt = _t1_receipt()
    receipt["checks"] = []
    report = _build_report(receipt, Path("/tmp/ph47"))
    assert report["t1_verification"]["t1_checks"] == 0
    assert "t1_verification:" not in format_report(report)
