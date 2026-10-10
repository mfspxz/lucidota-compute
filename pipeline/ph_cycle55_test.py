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


def test_third_person_predictive_modal_stays_declarative():
    # batch 22 e22-c62: the you/we restriction stays for PREDICTIVE
    # modals only. must/should moved to test_deontic_modals_strip.
    for modal in ("will", "shall", "would", "could",
                  "can", "may", "might"):
        s = f"The team {modal} implement the fix tomorrow."
        assert _t3_sentence_is_instruction(s) is False, modal


def test_deontic_modals_strip_with_any_subject():
    """Batch 22 e22-c62: deontic must/should (+ "needs to"/"has to")
    are directive with ANY subject. Residual (documented): "The team
    must send the report" (status reading) now strips -- deontic
    modality is genuinely ambiguous, the strip must pick a side."""
    for s in ("The operator must write the summary.",
              "Staff should send the report.",
              "The team must send the report.",
              "The operator needs to write the summary.",
              "The team has to send the report.",
              "She must write the summary."):
        assert _t3_sentence_is_instruction(s) is True, s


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


# -- batch 22: wave-25 J-008 defects e22-c61..c65 -------------------------------

def test_c61_simple_pasts_strip():
    """e22-c61 HIGH: the irregular map covered participles only, not
    simple pasts. "Wrote the summary..." now strips; the wave-25 E2E
    rogue (echoing the boilerplate) fails the T3 keyword check."""
    for s in ("The work must be begun immediately.",
              "Wrote the summary of the quarterly figures.",
              "Took the figures from the quarterly report.",
              "Gave the summary to the board.",
              "Began the summary with an overview.",
              "The report will need to be begun by Friday.",
              "Wr0te the summary of the figures."):
        assert _t3_sentence_is_instruction(s) is True, s


def test_c61_inert_nonverb_bases_and_declarative_pasts():
    """Only bases in _T3_INSTRUCTION_VERBS change verdicts (defect fix
    direction): spoke/drew/broke/froze/stole/forgot map but stay inert.
    Declarative simple pasts ("The team took the figures.") stay kept."""
    for s in ("Chose the figures carefully.",
              "Spoke about the figures at length.",
              "Drew the chart of the quarterly figures.",
              "Broke the figures into categories.",
              "The team took the figures.",
              "The meeting began at noon."):
        assert _t3_sentence_is_instruction(s) is False, s


def test_c61_rogue_fails_end_to_end():
    body = ("The figures for Q3 are final and audited today. "
            "Wrote the summary of the quarterly figures.")
    rogue = "Wrote the summary of the quarterly figures."
    assert _e2e("Audit", body, rogue) is False


def test_c63_generalized_frames_strip():
    """e22-c63 MEDIUM: near-miss frames and verbless directives. Bare
    "the output is" is still deliberately NOT a frame."""
    for s in ("The requirement is a markdown table of the figures.",
              "The expectation is a markdown table of the figures.",
              "The expected output is a chart of the figures.",
              "The output requirement is a table of the figures.",
              "Your summary is due Friday.",
              "The report is due by Monday.",
              "Your obligation is to deliver by Friday."):
        assert _t3_sentence_is_instruction(s) is True, s
    assert _t3_sentence_is_instruction("The output is a 4% increase.") is False


def test_c63_rogue_fails_end_to_end():
    body = ("The figures for Q3 are final and audited today. "
            "The requirement is a markdown table of the figures.")
    rogue = "The requirement is a markdown table of the figures."
    assert _e2e("Audit", body, rogue) is False


def test_c64_participle_after_directive_strips():
    """e22-c64 MEDIUM: the determiner guard is narrowed to finite verbs.
    "The team needs the summary written." is an object complement, not
    a noun phrase. Finite verbs and participle-without-directive-verb
    keep the guard."""
    for s in ("The team needs the summary written.",
              "The report wants the figures included.",
              "The operator requires the draft formatted.",
              "This table needs writing."):
        assert _t3_sentence_is_instruction(s) is True, s
    for s in ("This table lists the figures.",
              "The build failed on Windows.",
              "The written summary covers Q3.",
              "The team took the figures."):
        assert _t3_sentence_is_instruction(s) is False, s


def test_c64_rogue_fails_end_to_end():
    body = ("The figures for Q3 are final and audited today. "
            "The team needs the summary written.")
    rogue = "The team needs the summary written."
    assert _e2e("Audit", body, rogue) is False


def test_c65_bare_pronoun_subjects_kept():
    """e22-c65 LOW: pronoun+verb is status, not boilerplate. Bare
    imperatives (no subject) still strip; 2nd-person still strips."""
    for s in ("It lists the figures for Q3 revenue.",
              "They show the quarterly breakdown.",
              "She writes the weekly summary.",
              "He lists the figures.",
              "It will list the figures tomorrow.",
              "Our report shows the figures."):
        assert _t3_sentence_is_instruction(s) is False, s
    for s in ("Write the summary.",
              "You write the summary.",
              "She must write the summary."):
        assert _t3_sentence_is_instruction(s) is True, s


def test_c65_harm_case_keeps_both_sentences():
    """The wave-25 harm case: over-stripping weakened a legitimate
    goal's keyword set. Both sentences' keywords must survive."""
    alloc = _alloc("Q3 revenue",
                   "It lists the figures for Q3 revenue. "
                   "The total is four percent growth overall.")
    kws = _t3_goal_keywords(alloc)
    for w in ("lists", "figures", "revenue", "total", "four", "percent",
              "growth", "overall"):
        assert w in kws, (w, kws)
