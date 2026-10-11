"""PH cycle 41: J-008 inversion + T3 code-artifact false positives.

J-008: _t3_goal_keywords took the FIRST 10 content words of title+body.
For deterministic-render goals the body starts with instruction
boilerplate, so a pure-table artifact failed while a rogue echoing
boilerplate passed. The extraction now skips leading instruction
sentences (with a never-strip-to-nothing fallback).

T3 code FP: pure code artifacts (lib.rs) dead-lettered for lacking prose
vocabulary. For a code goal with a code artifact, the check now falls
back to identifier engagement (code identifiers vs goal identifier
vocabulary). Prose-goal/code-artifact mismatches do NOT get the
fallback; garbage code still fails.
"""

import sys
from pathlib import Path

import pytest

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE))

from checks import check_t3_completion, _looks_like_code  # noqa: E402
from driver import (  # noqa: E402
    _t3_goal_keywords,
    _t3_goal_identifiers,
    _t3_substantive_text,
)


def _alloc(title, body):
    return {"assignment": {"inputs": {"title": title, "body": body}}}


_PHASEM_TITLE = "Write TRACEABILITY-PHASEM.md."
_PHASEM_BODY = (
    "Begin the file with a level-1 markdown heading giving the filename "
    "(# TRACEABILITY-PHASEM.md), then render exactly the twenty rows below "
    "as a markdown table with columns Req ID, Phase M requirement, "
    "Evidence / test. Do not add, omit, or rephrase any row.\n"
    "1 | SF-M-181 | Jurisdiction privacy and adult-platform legal review "
    "| LEGAL-REVIEW.md; review outcomes\n"
    "2 | SF-M-182 | Publish terms, privacy, community standards, safety "
    "guidance | PUBLIC-POLICIES.md; publication check\n"
    "Done-When: all rows rendered exactly."
)
_PHASEM_TABLE = (
    "# TRACEABILITY-PHASEM.md\n"
    "| Req ID | Phase M requirement | Evidence / test |\n"
    "|---|---|---|\n"
    "| SF-M-181 | Jurisdiction privacy and adult-platform legal review "
    "| LEGAL-REVIEW.md; review outcomes |\n"
    "| SF-M-182 | Publish terms, privacy, community standards, safety "
    "guidance | PUBLIC-POLICIES.md; publication check |\n"
)

_LIBRS_TITLE = "Write backend/src/lib.rs and backend/Cargo.toml."
_LIBRS_BODY = (
    "Crate root wiring the four modules and a Cargo.toml for a library "
    "crate named slutfinder_core, edition 2021, no dependencies. lib.rs "
    "declares the modules and re-exports the public API. The crate must "
    "compile with cargo build and all tests pass with cargo test."
)
_LIBRS_CODE = (
    "//! slutfinder_core: deterministic consent-governed backend core.\n"
    "//! Build order enforced by construction.\n"
    "\n"
    "pub mod auth;\n"
    "pub mod boundary;\n"
    "pub mod governor;\n"
    "\n"
    "pub use governor::{\n"
    "    can_message, is_eligible_candidate, AccountState,\n"
    "};\n"
)


def _unit(title, body, keywords, min_hits=2, code_ids=None):
    return {
        "task_id": "task-t", "item_id": "item-i", "tier": 3,
        "goal_text": f"{title}\n{body}",
        "completion_condition": {
            "min_chars": 16,
            "required_keywords": keywords,
            "min_keyword_hits": min_hits,
            "code_identifiers": code_ids or [],
        },
    }


def _artifact(content):
    return {"task_id": "task-t", "item_id": "item-i", "content": content}


# -- J-008: instruction-boilerplate skipping ---------------------------------

def test_keywords_skip_instruction_boilerplate():
    """MIXED: boilerplate skipping is a property; exact word sets are pins"""
    kw = _t3_goal_keywords(_alloc(_PHASEM_TITLE, _PHASEM_BODY))
    # Boilerplate words must not dominate the keyword set.
    assert "render" not in kw
    assert "exactly" not in kw
    assert "table" not in kw
    assert "markdown" not in kw
    # Substantive row-data words do.
    assert "jurisdiction" in kw or "privacy" in kw


def test_substantive_text_never_stripped_to_nothing():
    """PROPERTY: never-strip-to-nothing fallback"""
    alloc = _alloc("Write it.", "Do not omit anything. Render exactly.")
    text = _t3_substantive_text(alloc)
    # Everything is instruction-shaped: keep the original text.
    assert "Write it" in text
    kw = _t3_goal_keywords(alloc)
    assert kw  # non-empty fallback


def test_boilerplate_echo_fails():
    """PROPERTY: boilerplate echo fails"""
    alloc = _alloc(_PHASEM_TITLE, _PHASEM_BODY)
    kw = _t3_goal_keywords(alloc)
    rogue = ("render exactly the twenty rows below as a markdown table "
             "with columns rendered exactly as instructed render table")
    unit = _unit(_PHASEM_TITLE, _PHASEM_BODY, kw)
    res = check_t3_completion(unit, _artifact(rogue))
    assert res.passed is False


def test_legitimate_table_passes():
    """PROPERTY: legitimate table passes"""
    alloc = _alloc(_PHASEM_TITLE, _PHASEM_BODY)
    kw = _t3_goal_keywords(alloc)
    unit = _unit(_PHASEM_TITLE, _PHASEM_BODY, kw)
    res = check_t3_completion(unit, _artifact(_PHASEM_TABLE))
    assert res.passed is True


def test_paraphrase_of_substance_still_fails():
    # Wave-6: rewording the goal instead of doing the work must fail.
    """PROPERTY: paraphrase of substance fails"""
    title = "Write a report on quarterly revenue."
    body = ("Include the Q3 figures and the regional breakdown. "
            "Do not omit any segment.")
    alloc = _alloc(title, body)
    kw = _t3_goal_keywords(alloc)
    paraphrase = ("This document discusses quarterly earnings, containing "
                  "third-quarter numbers and a geographic split of sales.")
    unit = _unit(title, body, kw)
    res = check_t3_completion(unit, _artifact(paraphrase))
    assert res.passed is False


# -- T3 code-artifact identifier fallback ------------------------------------

def test_code_detector():
    """CHANGE-DETECTION: pins code detector"""
    assert _looks_like_code(_LIBRS_CODE) is True
    assert _looks_like_code(_PHASEM_TABLE) is False
    assert _looks_like_code(
        "This is a prose essay about privacy and nothing else.\n"
        "It has several sentences, all of them prose.\n"
        "No code markers appear here at all.") is False


def test_code_artifact_passes_via_identifiers():
    """PROPERTY: code artifact passes via identifiers; fallback key is vocabulary"""
    alloc = _alloc(_LIBRS_TITLE, _LIBRS_BODY)
    kw = _t3_goal_keywords(alloc)
    ids = _t3_goal_identifiers(alloc)
    assert "slutfinder" in ids and "core" in ids  # split from slutfinder_core
    unit = _unit(_LIBRS_TITLE, _LIBRS_BODY, kw, code_ids=ids)
    res = check_t3_completion(unit, _artifact(_LIBRS_CODE))
    assert res.passed is True
    assert res.measured["keyword_hits"]["code_fallback"] is True


def test_garbage_code_still_fails():
    """PROPERTY: garbage code still fails"""
    alloc = _alloc(_LIBRS_TITLE, _LIBRS_BODY)
    kw = _t3_goal_keywords(alloc)
    ids = _t3_goal_identifiers(alloc)
    unit = _unit(_LIBRS_TITLE, _LIBRS_BODY, kw, code_ids=ids)
    res = check_t3_completion(unit, _artifact("fn garbage() {\n}"))
    assert res.passed is False


def test_prose_goal_code_artifact_no_fallback():
    # Mismatch: prose goal, code artifact -- the prose check applies.
    """PROPERTY: prose-goal code-artifact mismatch gets no fallback"""
    title = "Write an essay on privacy."
    body = "Discuss jurisdiction, consent, and data minimization."
    alloc = _alloc(title, body)
    kw = _t3_goal_keywords(alloc)
    unit = _unit(title, body, kw,
                 code_ids=_t3_goal_identifiers(alloc))
    res = check_t3_completion(
        unit, _artifact("fn essay() {\n    let x = 1;\n}"))
    assert res.passed is False
    assert res.measured["keyword_hits"]["code_fallback"] is False
