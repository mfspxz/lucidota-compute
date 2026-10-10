"""PH cycle 51: J-008 over-strip guard (wave21 LOW).

_t3_sentence_is_instruction tested bare verb membership with no
syntactic role check, so declarative status sentences were stripped as
instruction-shaped: "The team will implement the fix tomorrow" lost
team/fix/tomorrow from the keyword set, and an honest artifact about
the stripped sentence scored 0 hits and failed.

Now: a verb immediately preceded by a modal/future marker
(will/shall/must/would/could/should/can/may/might) is declarative
status, not an instruction; a verb after a determiner/possessive
("The output is a 4% increase") is a noun phrase, not an instruction.
Neither strips. Instructions with real signals (initial verb, deictic
pointer, do-not/never phrase, instruction frame) still strip.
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


# -- declarative sentences keep their substance --------------------------------

def test_modal_preceded_verb_not_stripped():
    # batch 22 e22-c62: predictive modals keep the you/we restriction;
    # deontic must/should are directive with any subject (covered by
    # the deontic test in the cycle-55 file).
    for modal in ("will", "shall", "would", "could"):
        s = f"The team {modal} implement the fix tomorrow."
        assert _t3_sentence_is_instruction(s) is False, modal


def test_determiner_preceded_verb_not_stripped():
    assert _t3_sentence_is_instruction(
        "The output is a 4% increase.") is False
    assert _t3_sentence_is_instruction(
        "The build failed on Windows.") is False
    assert _t3_sentence_is_instruction(
        "Our display is configured correctly.") is False
    assert _t3_sentence_is_instruction(
        "The print job finished overnight.") is False


def test_substance_kept_in_keywords():
    kws = _t3_goal_keywords(_alloc(
        "Deployment status",
        "The team will implement the fix tomorrow. "
        "Deployment is scheduled for Friday morning."))
    # keywords are >= 4 chars by construction; "fix" is 3.
    for w in ("team", "tomorrow", "deployment", "scheduled",
              "friday", "morning"):
        assert w in kws, w
    # The declarative sentence is kept whole, so its verb stays a
    # keyword too -- the guard protects the sentence, not the word.


def test_honest_artifact_about_declarative_passes():
    alloc = _alloc(
        "Deployment status",
        "The team will implement the fix tomorrow. "
        "Deployment is scheduled for Friday morning.")
    kws = _t3_goal_keywords(alloc)
    res = check_t3_completion(
        _unit("Deployment status",
              "The team will implement the fix tomorrow. "
              "Deployment is scheduled for Friday morning.", kws),
        _artifact("The team implemented the fix ahead of schedule."))
    assert res.passed is True


def test_substantive_text_keeps_declarative_sentence():
    text = _t3_substantive_text(_alloc(
        "Deployment status",
        "The team will implement the fix tomorrow. "
        "Deployment is scheduled for Friday morning."))
    assert "The team will implement the fix tomorrow" in text


# -- real instructions still strip ----------------------------------------------

def test_initial_verb_still_strips():
    assert _t3_sentence_is_instruction(
        "Implement the fix now.") is True
    assert _t3_sentence_is_instruction(
        "Render the figures as a markdown table.") is True


def test_please_verb_still_strips():
    assert _t3_sentence_is_instruction(
        "Please render the table.") is True


def test_prohibition_still_strips():
    assert _t3_sentence_is_instruction(
        "You must not include PII.") is True
    assert _t3_sentence_is_instruction(
        "Do not omit any rows.") is True


def test_deictic_still_strips():
    assert _t3_sentence_is_instruction(
        "The figures are shown below.") is True


def test_frame_still_strips():
    assert _t3_sentence_is_instruction(
        "I want a markdown table of the figures.") is True
