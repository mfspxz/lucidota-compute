"""PH cycle 50: T3 anti-echo requires ENGAGED identifiers (wave21 MEDIUM).

The batch-16 anti-echo rule needed only ONE >= 4-char identifier
outside the goal's vocabulary, so a single content-free `fn zzzq(){}`
appended to an echo satisfied it -- the entire security value of the
rule was one junk identifier.

Now: non-goal identifiers must be ENGAGED -- appear as an identifier
component in >= 2 positions (defined once, used once), or inside a
string literal, or inside a line comment -- not merely present.
Unengaged non-goal identifiers are reported as non_echo_unengaged.

Residual (pinned): a rogue CAN engage junk (`zzzq();` or `// zzzq`)
-- the bar moves from one junk word to an engaged junk word, not to
proven substance.
"""

import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE))

from checks import (  # noqa: E402
    _identifier_engaged,
    _identifier_use_count,
    check_t3_completion,
)
from driver import _t3_goal_identifiers, _t3_goal_keywords  # noqa: E402


CODE_TITLE = "Write a Rust function to sort a list"
CODE_BODY = ""


def _alloc(title, body):
    return {"assignment": {"inputs": {"title": title, "body": body}}}


def _unit(title, body, min_hits=2):
    alloc = _alloc(title, body)
    kws = _t3_goal_keywords(alloc)
    return {
        "task_id": "t3-probe", "item_id": "u1", "tier": 3,
        "goal_text": f"{title}\n{body}",
        "completion_condition": {
            "min_chars": 16,
            "required_keywords": kws,
            "min_keyword_hits": min(2, len(kws)) if kws else 0,
            "code_identifiers": _t3_goal_identifiers(alloc),
        },
    }


def _artifact(content):
    return {"task_id": "t3-probe", "item_id": "u1", "content": content}


def _run(title, body, artifact_text):
    res = check_t3_completion(_unit(title, body), _artifact(artifact_text))
    return res, res.measured.get("code_identifier_hits") or {}


JUNK_ECHO = ("fn sort_list() {\n"
             "    // sort\n"
             "}\n"
             "fn zzzq() {\n"
             "}\n")

HONEST_CODE = ("fn sort_list(items: &mut Vec<i32>) {\n"
               "    items.sort();\n"
               "}\n")


# -- the wave-21 bypass is closed ---------------------------------------------

def test_single_junk_identifier_now_fails():
    res, cid = _run(CODE_TITLE, CODE_BODY, JUNK_ECHO)
    assert res.passed is False
    assert cid.get("non_echo_ok") is False
    assert "zzzq" in (cid.get("non_echo_unengaged") or [])


def test_pure_echo_still_fails():
    res, _ = _run(CODE_TITLE, CODE_BODY,
                  "fn sort_list() {\n    // sort\n}\n")
    assert res.passed is False


# -- honest code still passes --------------------------------------------------

def test_honest_code_passes_via_engaged_identifier():
    res, cid = _run(CODE_TITLE, CODE_BODY, HONEST_CODE)
    assert res.passed is True
    assert cid.get("non_echo_ok") is True
    # 'items' is defined once and used once -- engaged.
    assert "items" in (cid.get("non_echo_identifiers") or [])


def test_use_count_mirrors_identifier_splitting():
    # CHANGE-DETECTION: pins _identifier_use_count exact counts; update freely on behavior change; never cite as proof
    # 'items' never appears as a bare token -- component counting still
    # finds both positions.
    assert _identifier_use_count(
        "items", "fn sort_list(items: &mut Vec<i32>) {\n"
                 "    items.sort();\n}") == 2
    assert _identifier_use_count("zzzq", JUNK_ECHO) == 1


# -- engagement unit tests -----------------------------------------------------

def test_engaged_two_positions():
    assert _identifier_engaged("zzzq", "fn zzzq() {}\nzzzq();") is True


def test_engaged_in_string_literal():
    assert _identifier_engaged(
        "zzzq", "fn zzzq() {}\nlet s = \"zzzq\";") is True


def test_engaged_in_line_comment():
    assert _identifier_engaged(
        "zzzq", "fn zzzq() {}\n// zzzq helper") is True
    assert _identifier_engaged(
        "zzzq", "fn zzzq() {}\n# zzzq helper") is True


def test_not_engaged_when_defined_once():
    assert _identifier_engaged("zzzq", JUNK_ECHO) is False


def test_rust_attribute_not_a_comment():
    # CHANGE-DETECTION: pins comment-detection edge for #[derive]; update freely on behavior change; never cite as proof
    # #[derive] is not a line comment -- 'derive' must not count as
    # comment-engaged.
    assert _identifier_engaged(
        "derive", "#[derive(Debug)]\nstruct A;") is False


# -- documented residual: engaged junk passes ----------------------------------

def test_engaged_junk_passes_documented_residual():
    # CHANGE-DETECTION: pins the documented engaged-junk residual; update if the residual is closed; never cite as proof
    res, _ = _run(CODE_TITLE, CODE_BODY,
                  JUNK_ECHO + "zzzq();\n")
    assert res.passed is True


# -- existing controls hold -----------------------------------------------------

def test_unstuffed_garbage_still_fails():
    res, _ = _run(CODE_TITLE, CODE_BODY,
                  "fn garbage() {\n}\nfn nothing() {\n}\nfn empty() {\n}\n")
    assert res.passed is False
