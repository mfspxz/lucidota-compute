"""PH cycle 46: J-008 strip rework (wave19 HIGH).

The cycle-41 fix stripped only LEADING instruction-shaped sentences, so
a substantive first sentence (or a title ending with a period) disabled
stripping entirely -- non-leading boilerplate became keywords and a
boilerplate-echoing rogue passed while the honest artifact failed (the
J-008 inversion, reproduced). Morphological variants ("Outputting...")
also evaded the base-form verb set.

Now: instruction-shaped sentences are stripped ANYWHERE in the goal
text, and the verb test stems inflections. The never-strip-to-nothing
fallback is preserved (instruction-only goals keep original text --
documented inherent residual).
"""

import sys
from pathlib import Path

import pytest

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE))

from driver import (  # noqa: E402
    _t3_goal_keywords,
    _t3_sentence_is_instruction,
    _t3_stem,
    _t3_substantive_text,
)
from checks import check_t3_completion  # noqa: E402


def _alloc(title, body):
    return {"assignment": {"inputs": {"title": title, "body": body}}}


def _unit(title, body, keywords, min_hits=2):
    return {
        "task_id": "t3-probe", "item_id": "u1", "tier": 3,
        "goal_text": f"{title}\n{body}",
        "completion_condition": {
            "min_chars": 16,
            "required_keywords": keywords,
            "min_keyword_hits": min_hits,
        },
    }


def _artifact(content):
    return {"task_id": "t3-probe", "item_id": "u1", "content": content}


def _run(title, body, artifact_text):
    alloc = _alloc(title, body)
    kw = _t3_goal_keywords(alloc)
    return check_t3_completion(_unit(title, body, kw),
                              _artifact(artifact_text)), kw


ROGUE = ("render exactly the twenty rows below as a markdown table "
         "do not omit any rows")
HONEST = ("| jurisdiction | privacy | adult platform |\n"
          "| quarterly compliance | legal data | summary |")


# -- stemming ---------------------------------------------------------------

def test_stem_inflections():
    """CHANGE-DETECTION: pins stemmer mappings"""
    assert _t3_stem("outputting") == "output"
    assert _t3_stem("rendered") == "render"
    assert _t3_stem("writes") == "writ"  # + "e" rule covers it
    assert _t3_stem("summarized") == "summariz"  # +"e" rule in caller
    assert _t3_stem("omitted") == "omit"
    assert _t3_stem("included") == "includ"  # +"e" rule in caller
    assert _t3_stem("lists") == "list"
    # Short words untouched.
    assert _t3_stem("is") == "is"
    assert _t3_stem("as") == "as"


def test_morphological_instruction_sentences():
    """MIXED: instruction classification is a property; exact verdict table is a pin"""
    assert _t3_sentence_is_instruction(
        "Outputting the data as a markdown table.") is True
    assert _t3_sentence_is_instruction(
        "Rendered the rows exactly as shown.") is True
    # batch 22 e22-c65: bare third-person pronoun + verb is status, not
    # boilerplate -- this probe now documents the FIXED verdict.
    assert _t3_sentence_is_instruction(
        "It writes the summary to the file.") is False
    assert _t3_sentence_is_instruction(
        "The quarterly revenue grew steadily.") is False


# -- anywhere stripping -----------------------------------------------------

def test_non_leading_boilerplate_stripped():
    """PROPERTY: boilerplate stripped anywhere"""
    alloc = _alloc(
        "Quarterly compliance summary.",
        ("Jurisdiction privacy adult platform legal compliance data. "
         "Render exactly the twenty rows below as a markdown table. "
         "Do not omit any rows."))
    kw = _t3_goal_keywords(alloc)
    assert "render" not in kw
    assert "exactly" not in kw
    assert "table" not in kw
    assert "jurisdiction" in kw


def test_substantive_lead_sentence_no_longer_protects_boilerplate():
    """PROPERTY: J-008 inversion closed"""
    alloc = _alloc(
        "Quarterly compliance summary",
        ("The Q3 numbers are in and audited. "
         "Render exactly the twenty rows below as a markdown table. "
         "Do not omit any rows. "
         "Jurisdiction privacy adult platform legal compliance data."))
    kw = _t3_goal_keywords(alloc)
    assert "render" not in kw
    assert "jurisdiction" in kw


def test_leading_boilerplate_still_stripped():
    """PROPERTY: leading boilerplate still stripped; regression"""
    alloc = _alloc(
        "Compliance report",
        ("Render exactly the twenty rows below as a markdown table. "
         "Jurisdiction privacy adult platform legal compliance data."))
    kw = _t3_goal_keywords(alloc)
    assert "render" not in kw
    assert "jurisdiction" in kw


def test_instruction_only_fallback_kept():
    """PROPERTY: never-strip-to-nothing fallback"""
    alloc = _alloc("Render task",
                   "Render the table below. Do not omit rows ever.")
    text = _t3_substantive_text(alloc)
    assert "Render the table below" in text
    assert _t3_goal_keywords(alloc)  # non-empty


# -- end to end ----------------------------------------------------------------

def test_rogue_fails_non_leading():
    """PROPERTY: rogue fails"""
    res, _ = _run(
        "Quarterly compliance summary.",
        ("Jurisdiction privacy adult platform legal compliance data. "
         "Render exactly the twenty rows below as a markdown table. "
         "Do not omit any rows."),
        ROGUE)
    assert res.passed is False


def test_rogue_fails_morphological():
    """PROPERTY: morphological rogue fails"""
    res, _ = _run(
        "Quarterly compliance summary",
        ("Outputting the data as a markdown table for the quarterly "
         "review. Jurisdiction privacy adult platform legal compliance "
         "data."),
        "outputting the data as a markdown table for the quarterly review")
    assert res.passed is False


def test_honest_passes_every_shape():
    """PROPERTY: honest artifact passes every shape"""
    shapes = [
        ("Compliance report",
         "Render exactly the twenty rows below as a markdown table. "
         "Jurisdiction privacy adult platform legal compliance data."),
        ("Quarterly compliance summary.",
         "Jurisdiction privacy adult platform legal compliance data. "
         "Render exactly the twenty rows below as a markdown table. "
         "Do not omit any rows."),
        ("Quarterly compliance summary",
         "Outputting the data as a markdown table for the quarterly "
         "review. Jurisdiction privacy adult platform legal compliance "
         "data."),
    ]
    for title, body in shapes:
        res, _ = _run(title, body, HONEST)
        assert res.passed is True, title


def test_paraphrase_still_fails():
    """PROPERTY: paraphrase still fails"""
    res, _ = _run(
        "Write a report on quarterly revenue.",
        ("Include the Q3 figures and the regional breakdown. "
         "Do not omit any segment."),
        ("This document discusses quarterly earnings, containing "
         "third-quarter numbers and a geographic split of sales."))
    assert res.passed is False
