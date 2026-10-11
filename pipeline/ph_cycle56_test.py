"""PH cycle 56: identifier positions, not components (wave23 MEDIUM).

_identifier_use_count counted snake_case/CamelCase COMPONENTS, so one
textual occurrence of `zzzq_zzzq` / `zzzqZzzq` scored 2 and satisfied
the ">= 2 positions" engagement bar with no call, no comment, no
string -- contradicting _identifier_engaged's own definition.

Now it counts distinct TEXTUAL OCCURRENCES (token positions): one
occurrence = one position even when the token splits into components.
A token still matches when the identifier is any one of its components
(`items` in `items.sort()`), but contributes at most one occurrence.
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

TITLE = "Sort helper"
BODY = "Write a function that sorts a list of integers in ascending order."


def _run(title, body, artifact_text):
    from driver import _check_unit_shapes  # noqa: E402
    alloc = {"task_id": "t1", "unit_ref": "u1",
             "assignment": {"inputs": {"title": title, "body": body}}}
    unit, artifact = _check_unit_shapes(
        3, alloc, {}, {"u1": artifact_text}, {}, {})
    return check_t3_completion(unit, artifact).passed


def test_single_token_doubles_count_one():
    # CHANGE-DETECTION: pins exact counts == 1; update freely on behavior change; never cite as proof
    assert _identifier_use_count("zzzq", "fn zzzq_zzzq() {}") == 1
    assert _identifier_use_count("zzzq", "fn zzzqZzzq() {}") == 1


def test_distinct_tokens_count_distinctly():
    # CHANGE-DETECTION: pins exact counts; update freely on behavior change; never cite as proof
    assert _identifier_use_count("zzzq", "fn zzzq() {}\nzzzq();") == 2
    assert _identifier_use_count(
        "items",
        "fn sort_list(items: &mut Vec<i32>) {\n    items.sort();\n}") == 2
    assert _identifier_use_count("items", "items.sort()") == 1


def test_single_token_double_not_engaged():
    assert _identifier_engaged("zzzq", "fn zzzq_zzzq() {}") is False
    assert _identifier_engaged("zzzq", "fn zzzqZzzq() {}") is False


def test_def_plus_call_still_engaged():
    assert _identifier_engaged("zzzq", "fn zzzq() {}\nzzzq();") is True


def test_wave23_doubles_fail_end_to_end():
    assert _run(TITLE, BODY,
                "fn sort_list() {\n}\nfn zzzq_zzzq() {\n}\n") is False
    assert _run(TITLE, BODY,
                "fn sort_list() {\n}\nfn zzzqZzzq() {\n}\n") is False


def test_single_junk_still_fails():
    assert _run(TITLE, BODY,
                "fn sort_list() {\n}\nfn zzzq() {\n}\n") is False


def test_honest_code_still_passes():
    assert _run(TITLE, BODY,
                "fn sort_list(items: Vec<i32>) -> Vec<i32> {\n"
                "    let mut out = items.clone();\n"
                "    out.sort();\n"
                "    out\n}\n") is True
