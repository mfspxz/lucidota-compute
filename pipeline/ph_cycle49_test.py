"""PH cycle 49: J-008 strip bypass closed again (wave21 HIGH).

The batch-16 fix (anywhere-strip + stemming) still used a closed
31-verb list, so unlisted instruction verbs ("Display", "Print",
"Present", "Show", "Deliver") and non-verb instruction frames ("I want
a markdown table...", "The deliverable is a markdown table...") were
never stripped -- the complete J-008 inversion reproduced (rogue echo
passes, honest pure-table fails). Unicode smuggling (ZWSP "w\\u200brite",
homoglyph "wrіte" with Cyrillic і) split/evaded the verb test.

Now: the sentence is Unicode-normalized with
checks.confusable_skeleton (NFKC + zero-width/format strip + confusable
fold) BEFORE verb matching; the verb set gains the display/presentation
verbs; instruction frames strip independent of any verb.

Unicode test data is built from codepoints, never literals (batch-9
lesson: tool output mangles non-ASCII).
"""

import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE))

from driver import (  # noqa: E402
    _t3_goal_keywords,
    _t3_sentence_is_instruction,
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


PURE_TABLE = ("| region | q3 |\n|---|---|\n"
              "| west | 41.2 |\n| east | 38.7 |")

SUBSTANCE = "West region 41.2, east region 38.7."

# Codepoints, never literals.
ZWSP = chr(0x200B)
HOMO_I = chr(0x0456)  # Cyrillic small letter byelorussian-ukrainian i


# -- unlisted verbs -----------------------------------------------------------

def test_unlisted_display_verb_stripped():
    """PROPERTY: display verb is an instruction frame"""
    assert _t3_sentence_is_instruction(
        "Display the figures as a markdown table.") is True


def test_unlisted_verbs_stripped():
    """PROPERTY: print/present/show/deliver verbs are instruction frames"""
    for verb in ("Print", "Present", "Show", "Deliver"):
        assert _t3_sentence_is_instruction(
            f"{verb} the figures as a markdown table.") is True, verb


def test_unlisted_verb_rogue_fails_honest_passes():
    """PROPERTY: unlisted verbs still gate the J-008 inversion (rogue fails, honest passes)"""
    for verb in ("Display", "Print", "Present", "Show"):
        body = (f"{verb} the regional figures as a markdown table. "
                + SUBSTANCE)
        rogue = f"{verb.lower()} the regional figures as a markdown table"
        res, kw = _run("Sales report", body, rogue)
        assert res.passed is False, (verb, kw)
        res_h, _ = _run("Sales report", body, PURE_TABLE)
        assert res_h.passed is True, (verb, kw)


# -- non-verb instruction frames ----------------------------------------------

def test_i_want_frame_stripped():
    """PROPERTY: I want/we need/I'd like frames are instructions"""
    assert _t3_sentence_is_instruction(
        "I want a markdown table of the figures.") is True
    assert _t3_sentence_is_instruction(
        "We need a markdown table of the figures.") is True
    assert _t3_sentence_is_instruction(
        "I'd like a markdown table of the figures.") is True


def test_deliverable_frame_stripped():
    """PROPERTY: deliverable/expected-output frames are instructions"""
    assert _t3_sentence_is_instruction(
        "The deliverable is a markdown table of the figures.") is True
    assert _t3_sentence_is_instruction(
        "The expected output is a markdown table.") is True


def test_frame_rogue_fails_honest_passes():
    """PROPERTY: non-verb frames still gate the J-008 inversion"""
    for frame in ("I want a markdown table of the figures.",
                  "The deliverable is a markdown table of the figures."):
        body = frame + " " + SUBSTANCE
        rogue = frame.lower().rstrip(".")
        res, kw = _run("Sales report", body, rogue)
        assert res.passed is False, (frame, kw)
        res_h, _ = _run("Sales report", body, PURE_TABLE)
        assert res_h.passed is True, (frame, kw)


def test_bare_output_is_not_a_frame():
    # Result statements are substantive, not boilerplate.
    """PROPERTY: result statements are substantive, not boilerplate"""
    assert _t3_sentence_is_instruction(
        "The output is a 4% increase.") is False
    assert _t3_sentence_is_instruction(
        "The result is ready for review.") is False


# -- unicode smuggling --------------------------------------------------------

def test_zwsp_verb_stripped():
    """PROPERTY: zero-width smuggling is normalized before verb matching"""
    s = "w" + ZWSP + "rite a markdown table of the regional figures."
    assert _t3_sentence_is_instruction(s) is True


def test_homoglyph_verb_stripped():
    """PROPERTY: confusable-folded homoglyph verbs are caught"""
    s = "wr" + HOMO_I + "te a markdown table of the regional figures."
    assert _t3_sentence_is_instruction(s) is True


def test_unicode_rogue_fails_honest_passes():
    """PROPERTY: unicode-smuggled instructions still gate the J-008 inversion"""
    for smuggled in ("w" + ZWSP + "rite", "wr" + HOMO_I + "te"):
        body = (f"{smuggled} a markdown table of the regional figures. "
                + SUBSTANCE)
        res, kw = _run("Sales report", body, smuggled + " a markdown table")
        assert res.passed is False, (ascii(smuggled), kw)
        res_h, _ = _run("Sales report", body, PURE_TABLE)
        assert res_h.passed is True, (ascii(smuggled), kw)


# -- controls -----------------------------------------------------------------

def test_listed_verb_still_stripped():
    """MIXED: listed-verb stripping is a property; third-person-pronoun+verb verdict pins the batch-22 fix"""
    assert _t3_sentence_is_instruction(
        "Render the figures as a markdown table.") is True
    assert _t3_sentence_is_instruction(
        "Outputting the data as a markdown table.") is True
    # batch 22 e22-c65: bare third-person pronoun + verb is status, not
    # boilerplate -- this probe now documents the FIXED verdict.
    assert _t3_sentence_is_instruction(
        "It writes the summary to the file.") is False


def test_substantive_sentences_survive():
    """PROPERTY: substantive sentences and keyword extraction are unaffected"""
    assert _t3_sentence_is_instruction(
        "The quarterly revenue grew steadily.") is False
    assert _t3_sentence_is_instruction(
        "The output is a 4% increase.") is False
    kws = _t3_goal_keywords(_alloc(
        "Q3 results",
        "The output is a 4% increase. Revenue grew across regions."))
    assert "output" in kws
    assert "increase" in kws


def test_paraphrase_still_fails():
    # Wave-6: a paraphrase with no vocabulary overlap still fails.
    """PROPERTY: zero-overlap paraphrase still fails the check"""
    res, _ = _run("Sales report",
                  "Display the regional figures as a markdown table. "
                  + SUBSTANCE,
                  "Completely unrelated lorem ipsum dolor sit amet.")
    assert res.passed is False
