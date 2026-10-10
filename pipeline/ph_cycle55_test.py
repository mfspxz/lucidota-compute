"""PH cycle 55: J-008 strip v3 (wave23 HIGH).

Four independent evasions of the batch-18 strip, each reproducing the
J-008 inversion end-to-end through the real check_t3_completion:

(a) second-person modal directives: the cycle-51 declarative guard
    treated every modal+verb as status, but "You will/must write" and
    "We will deliver" are commands. Now modal+verb with a you/we
    subject is an instruction; with any other subject it stays
    declarative.
(b) irregular past participles: _t3_stem strips only regular
    inflections, so shown/written/given/taken never matched. An
    irregular participle -> base map runs before stemming.
(c) unlisted instruction frames: "You need ...", "We would / We'd
    like ...", "Remember to ..." added to _T3_INSTRUCTION_FRAMES.
(d) leet-1 verbs: the strip used the single default skeleton fold
    (1->l), so "wr1te"/"D1splay" folded to non-words. Both folds
    (1->l AND 1->i) are tried like the denylist scanners do.
"""

import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE))

from driver import (  # noqa: E402
    _t3_goal_keywords,
    _t3_sentence_is_instruction,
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


def _e2e(title, body, artifact_text):
    alloc = {"task_id": "t1", "unit_ref": "u1",
             "assignment": {"inputs": {"title": title, "body": body}}}
    from driver import _check_unit_shapes  # noqa: E402
    unit, artifact = _check_unit_shapes(
        3, alloc, {}, {"u1": artifact_text}, {}, {})
    res = check_t3_completion(unit, artifact)
    return res.passed


# -- (a) second-person modal directives ----------------------------------------

def test_second_person_modal_directives_strip():
    for s in ("You will write the summary by Friday.",
              "You must write the summary.",
              "You should send the figures today.",
              "You can display the figures now.",
              "We will deliver the report on Friday."):
        assert _t3_sentence_is_instruction(s) is True, s


def test_third_person_modal_stays_declarative():
    for modal in ("will", "shall", "must", "would", "could", "should",
                  "can", "may", "might"):
        s = f"The team {modal} implement the fix tomorrow."
        assert _t3_sentence_is_instruction(s) is False, modal


# -- (b) irregular past participles --------------------------------------------

def test_irregular_participles_strip():
    for s in ("The figures must be shown as a chart.",
              "The summary must be written by Friday.",
              "The data should be given as CSV.",
              "The figures should be taken from Q3."):
        assert _t3_sentence_is_instruction(s) is True, s


# -- (c) new instruction frames -------------------------------------------------

def test_new_instruction_frames_strip():
    for s in ("You need a markdown table of the figures.",
              "We would like a chart of the figures.",
              "We'd like a chart of the figures.",
              "Remember to cite your sources."):
        assert _t3_sentence_is_instruction(s) is True, s


# -- (d) leet-1 verbs (dual fold) ------------------------------------------------

def test_leet1_verbs_strip():
    for s in ("Please wr1te a markdown table of the figures.",
              "D1splay the figures as a markdown table.",
              "L1st the quarterly figures.",
              "Bu1ld a summary table."):
        assert _t3_sentence_is_instruction(s) is True, s


# -- end-to-end: rogues fail, honest artifacts pass ------------------------------

def test_wave23_rogues_fail_end_to_end():
    cases = [
        ("You will write the summary by Friday. The summary covers quarterly revenue figures and regional breakdowns.",
         "You will write the summary by Friday. You will write the summary by Friday."),
        ("The figures must be shown as a chart. The chart covers quarterly revenue and regional breakdowns.",
         "The figures must be shown as a chart. The figures must be shown as a chart."),
        ("We would like a chart of the figures. The chart covers quarterly revenue and regional breakdowns.",
         "We would like a chart of the figures. We would like a chart of the figures."),
        ("Please wr1te a markdown table of the figures. The table covers quarterly revenue and regional breakdowns.",
         "Please write a markdown table of the figures. Please write a markdown table of the figures."),
        ("D1splay the figures as a markdown table. The table covers quarterly revenue and regional breakdowns.",
         "Display the figures as a markdown table. Display the figures as a markdown table."),
    ]
    for body, rogue in cases:
        assert _e2e("Quarterly figures", body, rogue) is False, body[:40]


def test_honest_table_passes_stripped_goal():
    body = ("Write a markdown table of the figures. "
            "The table covers quarterly revenue and regional breakdowns.")
    honest = ("| Quarter | Revenue |\n|---|---|\n| Q1 | 10.2M |\n"
              "quarterly revenue regional breakdowns table")
    assert _e2e("Quarterly figures", body, honest) is True


def test_declaratives_still_kept():
    for s in ("The team will implement the fix tomorrow.",
              "The output is a 4% increase.",
              "This table lists the figures.",
              "The report shows quarterly figures.",
              "The build includes tests."):
        assert _t3_sentence_is_instruction(s) is False, s
