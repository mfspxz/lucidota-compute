"""PH cycle 57: noun-phrase subject guard (wave23 LOW).

The cycle-51 declarative guard inspected only the immediately preceding
word, so verbs with a noun-phrase subject were stripped as
instruction-shaped: "This table lists the figures" lost table/figures
from the keyword set and an honest artifact about the stripped sentence
failed while a rogue echoing the surviving sentence passed.

Now a verb whose subject is a non-pronoun noun phrase (determiner +
noun immediately before the verb, no imperative framing) is
declarative, not an instruction.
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


def test_noun_subject_sentences_not_stripped():
    for s in ("This table lists the figures.",
              "The report shows quarterly figures.",
              "The build includes tests.",
              "The summary describes the outcome.",
              "Your report shows the figures."):
        assert _t3_sentence_is_instruction(s) is False, s


def test_wave21_low_controls_hold():
    for s in ("The team will implement the fix tomorrow.",
              "The output is a 4% increase.",
              "The build failed on Windows."):
        assert _t3_sentence_is_instruction(s) is False, s


def test_substance_kept_in_keywords():
    kws = _t3_goal_keywords(_alloc(
        "Q3 numbers",
        "The report shows quarterly figures. "
        "Contact Jane in accounting for access to the raw data."))
    for w in ("report", "shows", "quarterly", "figures"):
        assert w in kws, w


def test_honest_artifact_about_noun_subject_passes():
    alloc = _alloc(
        "Q3 numbers",
        "The report shows quarterly figures. "
        "Contact Jane in accounting for access to the raw data.")
    kws = _t3_goal_keywords(alloc)
    res = check_t3_completion(
        _unit("Q3 numbers",
              "The report shows quarterly figures. "
              "Contact Jane in accounting for access to the raw data.",
              kws),
        _artifact("Q1: 10.2M, Q2: 11.7M, Q3: 9.8M quarterly figures "
                  "by region."))
    assert res.passed is True


def test_directives_still_strip():
    for s in ("You will write the summary by Friday.",
              "We will deliver the report on Friday.",
              "Write a markdown table of the figures.",
              "The figures must be shown as a chart.",
              "Remember to cite your sources."):
        assert _t3_sentence_is_instruction(s) is True, s
