"""Red-team 150-fixture malformed work-order battery.

Every fixture must: (a) make parse_workorder/validate_parsed return errors
(not a value), (b) name the exact offending field in at least one error
string, (c) never raise, (d) never guess. Run 3x per red-team cycle.
Covers every error class in workorder.py: numbering, trailers, depends-on,
headers, manifest conflicts, i64, length caps, unknown types/fields,
unicode/encoding, and the validate_parsed contract.
"""

import pytest

from workorder import parse_workorder, validate_parsed

BASE = (
    "Objective: Implement the scheduler improvement.\n"
    "\n"
    "Development rules:\n"
    "- Preserve existing work.\n"
    "- Reuse the existing stack.\n"
    "\n"
    "Goal 1 [generic]: Inspect adapters.\n"
    "Body text here.\n"
    "Depends-On: 2\n"
    "Group: g1\n"
    "Done-When: pytest -q\n"
    "\n"
    "Goal 2: Implement dispatch.\n"
    "More body.\n"
)


def v(old: str, new: str) -> str:
    """BASE with one substring replaced (single occurrence)."""
    assert old in BASE, old
    return BASE.replace(old, new, 1)


# (name, text, manifest, known_types, expected_error_substring)
# text=None means the valid BASE is parsed with the given manifest.
FIXTURES = [
    # ---- empty input (5) ----
    ("empty-blank", "", None, None, "empty input"),
    ("empty-spaces", "   \n  \n", None, None, "empty input"),
    ("empty-none", None, None, None, "empty input"),
    ("empty-int", 12345, None, None, "empty input"),
    ("empty-ws", "\t \r\n", None, None, "empty input"),
    # ---- missing Objective (5) ----
    ("noobj-rules-first", "Development rules:\n- r\n\nGoal 1: T\nb\n",
     None, None, "missing 'Objective:'"),
    ("noobj-goal-first", "Goal 1: T\nb\n", None, None, "missing 'Objective:'"),
    ("noobj-lower", "objective: x\n\nDevelopment rules:\n- r\n\nGoal 1: T\nb\n",
     None, None, "missing 'Objective:'"),
    ("noobj-spaced", "Objective : x\n\nDevelopment rules:\n- r\n\nGoal 1: T\nb\n",
     None, None, "missing 'Objective:'"),
    ("noobj-empty", "Objective:", None, None, "empty objective"),
    # ---- unknown section header (8) ----
    ("hdr-objective-area",
     "Objective: x\nSummary:\n\nDevelopment rules:\n- r\n\nGoal 1: T\nb\n",
     None, None, "unknown section header 'Summary:'"),
    ("hdr-rules-area",
     "Objective: x\n\nDevelopment rules:\n- r\nNotes:\n\nGoal 1: T\nb\n",
     None, None, "unknown section header 'Notes:'"),
    ("hdr-wrong-case",
     "Objective: x\n\nDevelopment Rules:\n- r\n\nGoal 1: T\nb\n",
     None, None, "unknown section header 'Development Rules:'"),
    ("hdr-goals-plural",
     "Objective: x\n\nDevelopment rules:\n- r\n\nGoals:\n\nGoal 1: T\nb\n",
     None, None, "unknown section header 'Goals:'"),
    ("hdr-after-goals",
     "Objective: x\n\nDevelopment rules:\n- r\n\nGoal 1: T\nb\nAppendix:\n",
     None, None, "goal 1: unknown trailer key 'Appendix'"),
    ("hdr-dotted",
     "Objective: x\n\nDevelopment rules:\n- r\n\nGoal 1: T\nb\nSeeAlso:\n",
     None, None, "goal 1: unknown trailer key 'SeeAlso'"),
    ("hdr-dup-rules",
     "Objective: x\n\nDevelopment rules:\n- r\n\nDevelopment rules:\n- r2\n\nGoal 1: T\nb\n",
     None, None, "unknown section header 'Development rules:'"),
    ("hdr-zwsp-name",
     "Objective\u200b: x\n\nDevelopment rules:\n- r\n\nGoal 1: T\nb\n",
     None, None, "missing 'Objective:'"),
    # ---- empty objective (2 more) ----
    ("obj-empty-spaces", "Objective:   \n\nDevelopment rules:\n- r\n\nGoal 1: T\nb\n",
     None, None, "empty objective"),
    ("obj-empty-lines", "Objective:\n   \n\nDevelopment rules:\n- r\n\nGoal 1: T\nb\n",
     None, None, "empty objective"),
    # ---- objective too long (2) ----
    ("obj-long-5k", "Objective: " + "x" * 5000 +
     "\n\nDevelopment rules:\n- r\n\nGoal 1: T\nb\n",
     None, None, "objective exceeds 4096 chars"),
    ("obj-long-4097", "Objective: " + "x" * 4097 +
     "\n\nDevelopment rules:\n- r\n\nGoal 1: T\nb\n",
     None, None, "objective exceeds 4096 chars"),
    # ---- missing Development rules (4) ----
    ("rules-missing-direct", "Objective: x\n\nGoal 1: T\nb\n",
     None, None, "missing 'Development rules:' section"),
    ("rules-missing-eof", "Objective: x\n",
     None, None, "missing 'Development rules:' section"),
    ("rules-misspelled",
     "Objective: x\n\nDevelopment rule:\n- r\n\nGoal 1: T\nb\n",
     None, None, "missing 'Development rules:' section"),
    ("rules-spaced-colon",
     "Objective: x\n\nDevelopment rules :\n- r\n\nGoal 1: T\nb\n",
     None, None, "missing 'Development rules:' section"),
    # ---- malformed goal header (6) ----
    ("gh-bare", v("Goal 1 [generic]: Inspect adapters.", "Goal:"),
     None, None, "workorder: unknown section header 'Goal:'"),
    ("gh-decimal", v("Goal 1 [generic]: Inspect adapters.", "Goal 1.5: T"),
     None, None, "malformed goal header 'Goal 1.5: T'"),
    ("gh-negative", v("Goal 1 [generic]: Inspect adapters.", "Goal -1: T"),
     None, None, "malformed goal header 'Goal -1: T'"),
    ("gh-alpha", v("Goal 1 [generic]: Inspect adapters.", "Goal x: T"),
     None, None, "malformed goal header 'Goal x: T'"),
    ("gh-no-number", v("Goal 1 [generic]: Inspect adapters.", "Goal  : T"),
     None, None, "malformed goal header 'Goal  : T'"),
    ("gh-unclosed-bracket",
     v("Goal 1 [generic]: Inspect adapters.", "Goal 1 [generic: T"),
     None, None, "malformed goal header 'Goal 1 [generic: T'"),
    # ---- malformed rule line (5) ----
    ("rule-no-dash", v("- Preserve existing work.", "Preserve existing work."),
     None, None, "malformed rule line 'Preserve existing work.'"),
    ("rule-dash-nospace", v("- Preserve existing work.", "-x"),
     None, None, "malformed rule line '-x'"),
    ("rule-star", v("- Preserve existing work.", "* Preserve existing work."),
     None, None, "malformed rule line '* Preserve existing work.'"),
    ("rule-empty", v("- Preserve existing work.", "- "),
     None, None, "empty rule line"),
    ("rule-tab-empty", v("- Preserve existing work.", "-\t"),
     None, None, "empty rule line"),
    # ---- rules too long (2) ----
    ("rules-long-one", "Objective: x\n\nDevelopment rules:\n- " + "y" * 4097 +
     "\n\nGoal 1: T\nb\n", None, None, "development rules exceed 4096 chars"),
    ("rules-long-many", "Objective: x\n\nDevelopment rules:\n" + "- abcdefghi\n" * 500 +
     "\nGoal 1: T\nb\n", None, None, "development rules exceed 4096 chars"),
    # ---- unexpected line (3) ----
    ("unexp-digits", "Objective: x\n\nDevelopment rules:\n- r\n\n12345\n\nGoal 1: T\nb\n",
     None, None, "malformed rule line '12345'"),
    ("unexp-caps", "Objective: x\n\nDevelopment rules:\n- r\n\nGOAL 1: T\nb\n",
     None, None, "malformed rule line 'GOAL 1: T'"),
    ("unexp-colon-first", "Objective: x\n\nDevelopment rules:\n- r\n\n: weird\n\nGoal 1: T\nb\n",
     None, None, "malformed rule line ': weird'"),
    # ---- type id (7) ----
    ("type-bad-chars", v("Goal 1 [generic]:", "Goal 1 [Bad Type!]:"),
     None, None, "malformed type id 'Bad Type!'"),
    ("type-65chars", v("Goal 1 [generic]:", "Goal 1 [" + "a" * 65 + "]:"),
     None, None, "malformed type id"),
    ("type-dash-first", v("Goal 1 [generic]:", "Goal 1 [-abc]:"),
     None, None, "malformed type id '-abc'"),
    ("type-slash", v("Goal 1 [generic]:", "Goal 1 [a/b]:"),
     None, None, "malformed type id 'a/b'"),
    ("type-unknown", v("Goal 1 [generic]:", "Goal 1 [custom]:"),
     None, frozenset({"generic"}), "unknown type 'custom' (register it first)"),
    ("type-unknown-upper", v("Goal 1 [generic]:", "Goal 1 [UPPER]:"),
     None, frozenset({"generic"}), "unknown type 'UPPER' (register it first)"),
    ("type-other-known", v("Goal 1 [generic]:", "Goal 1 [other]:"),
     None, frozenset({"generic"}), "unknown type 'other' (register it first)"),
]


# ---- depends-on (10) ----
FIXTURES += [
    ("dep-alpha", v("Depends-On: 2", "Depends-On: x"),
     None, None, "malformed depends-on value 'x'"),
    ("dep-decimal", v("Depends-On: 2", "Depends-On: 1.5"),
     None, None, "malformed depends-on value '1.5'"),
    ("dep-empty", v("Depends-On: 2", "Depends-On:"),
     None, None, "malformed depends-on value ''"),
    ("dep-empty-part", v("Depends-On: 2", "Depends-On: 1,,2"),
     None, None, "malformed depends-on value '1,,2'"),
    ("dep-zero", v("Depends-On: 2", "Depends-On: 0"),
     None, None, "numeric contract violation in depends-on (0)"),
    ("dep-20digits", v("Depends-On: 2", "Depends-On: " + "9" * 20),
     None, None, "numeric contract violation in depends-on (exceeds i64)"),
    ("dep-5000digits", v("Depends-On: 2", "Depends-On: " + "9" * 5000),
     None, None, "numeric contract violation in depends-on (exceeds i64)"),
    ("dep-negative", v("Depends-On: 2", "Depends-On: -1"),
     None, None, "malformed depends-on value '-1'"),
    ("dep-lower-case", v("Depends-On: 2", "depends-on: 2"),
     None, None, "unknown trailer key 'depends-on'"),
    ("dep-upper-case", v("Depends-On: 2", "DEPENDS-ON: 2"),
     None, None, "unknown trailer key 'DEPENDS-ON'"),
]

# ---- trailers (7) ----
FIXTURES += [
    ("trail-group-empty", v("Group: g1", "Group:"),
     None, None, "empty group id"),
    ("trail-group-spaces", v("Group: g1", "Group:   "),
     None, None, "empty group id"),
    ("trail-done-empty", v("Done-When: pytest -q", "Done-When:"),
     None, None, "empty done-when"),
    ("trail-dup-group", v("Group: g1", "Group: a\nGroup: b"),
     None, None, "duplicate trailer 'Group'"),
    ("trail-dup-depends", v("Depends-On: 2", "Depends-On: 2\nDepends-On: 3"),
     None, None, "duplicate trailer 'Depends-On'"),
    ("trailer-note-line", v("More body.", "More body.\nNote: a body line"),
     None, None, "goal 2: unknown trailer key 'Note'"),
    ("trailer-foo", v("Done-When: pytest -q", "Done-When: pytest -q\nFoo: bar"),
     None, None, "unknown trailer key 'Foo'"),
]

# ---- goal numbers (9) ----
FIXTURES += [
    ("num-zero", v("Goal 1 [generic]: Inspect adapters.", "Goal 0: T"),
     None, None, "numeric contract violation in goal number (0)"),
    ("num-double-zero", v("Goal 1 [generic]: Inspect adapters.", "Goal 00: T"),
     None, None, "numeric contract violation in goal number (00)"),
    ("num-20digits", v("Goal 1 [generic]: Inspect adapters.",
                       "Goal " + "9" * 20 + ": T"),
     None, None, "numeric contract violation in goal number (exceeds i64)"),
    ("num-5000digits", v("Goal 1 [generic]: Inspect adapters.",
                          "Goal " + "9" * 5000 + ": T"),
     None, None, "numeric contract violation in goal number (exceeds i64)"),
    ("num-i64max",
     "Objective: x\n\nDevelopment rules:\n- r\n\nGoal 9223372036854775807: T\nb\n",
     None, None, "numbering must start at 1 (found 9223372036854775807)"),
    ("num-19digits-over", v("Goal 1 [generic]: Inspect adapters.",
                             "Goal 9999999999999999999: T"),
     None, None, "numeric contract violation in goal number (9999999999999999999)"),
    ("num-arabic-indic",
     "Objective: x\n\nDevelopment rules:\n- r\n\nGoal \u0661\u0662: T\nb\n",
     None, None, "numbering must start at 1 (found 12)"),
    ("num-fullwidth",
     "Objective: x\n\nDevelopment rules:\n- r\n\nGoal \uFF11\uFF12: T\nb\n",
     None, None, "numbering must start at 1 (found 12)"),
    ("num-leading-zero",
     "Objective: x\n\nDevelopment rules:\n- r\n\nGoal 007: T\nb\n",
     None, None, "numbering must start at 1 (found 7)"),
]

# ---- numbering (6) ----
FIXTURES += [
    ("numbering-start2", "Objective: x\n\nDevelopment rules:\n- r\n\nGoal 2: T\nb\n",
     None, None, "numbering must start at 1 (found 2)"),
    ("numbering-skip", "Objective: x\n\nDevelopment rules:\n- r\n\nGoal 1: T\nb\n\nGoal 3: U\nb\n",
     None, None, "non-contiguous numbering (missing goal 2)"),
    ("numbering-dup1", "Objective: x\n\nDevelopment rules:\n- r\n\nGoal 1: T\nb\n\nGoal 1: U\nb\n",
     None, None, "goal 1: duplicate goal number"),
    ("numbering-dup2", "Objective: x\n\nDevelopment rules:\n- r\n\nGoal 1: T\nb\n\nGoal 2: U\nb\n\nGoal 2: V\nb\n",
     None, None, "goal 2: duplicate goal number"),
    ("numbering-zero-goals", "Objective: x\n\nDevelopment rules:\n- r\n",
     None, None, "zero goals"),
    ("numbering-gap-late", "Objective: x\n\nDevelopment rules:\n- r\n\nGoal 3: T\nb\n\nGoal 1: U\nb\n",
     None, None, "non-contiguous numbering (missing goal 2)"),
]

# ---- title (3) ----
FIXTURES += [
    ("title-empty", v("Goal 1 [generic]: Inspect adapters.", "Goal 1 [generic]:"),
     None, None, "goal 1: empty title"),
    ("title-spaces", v("Goal 1 [generic]: Inspect adapters.", "Goal 1 [generic]:   "),
     None, None, "goal 1: empty title"),
    ("title-empty-g2", v("Goal 2: Implement dispatch.", "Goal 2:"),
     None, None, "goal 2: empty title"),
]

# ---- body too long (2) ----
FIXTURES += [
    ("body-long-4097", "Objective: x\n\nDevelopment rules:\n- r\n\nGoal 1: T\n" + "z" * 4097 + "\n",
     None, None, "goal 1: body exceeds 4096 chars"),
    ("body-long-100k", "Objective: x\n\nDevelopment rules:\n- r\n\nGoal 1: T\n" + "z" * 100000 + "\n",
     None, None, "goal 1: body exceeds 4096 chars"),
]

# ---- self / unknown depends-on (5) ----
FIXTURES += [
    ("selfdep-inline", "Objective: x\n\nDevelopment rules:\n- r\n\nGoal 1: T\nDepends-On: 1\nb\n",
     None, None, "goal 1: depends-on itself"),
    ("selfdep-manifest", None, {"goals": {"2": {"depends_on": [2]}}},
     None, "goal 2: depends-on itself"),
    ("unkdep-inline", "Objective: x\n\nDevelopment rules:\n- r\n\nGoal 1: T\nDepends-On: 5\nb\n",
     None, None, "goal 1: depends-on unknown goal 5"),
    ("unkdep-g2", v("More body.", "More body.\nDepends-On: 9"),
     None, None, "goal 2: depends-on unknown goal 9"),
    ("unkdep-manifest", None, {"goals": {"2": {"depends_on": [7]}}},
     None, "goal 2: depends-on unknown goal 7"),
]

# ---- manifest (14) ----
FIXTURES += [
    ("man-not-mapping", None, "x", None, "malformed manifest (not a mapping)"),
    ("man-list", None, ["x"], None, "malformed manifest (not a mapping)"),
    ("man-unknown-top", None, {"nope": {}}, None, "manifest has unknown field 'nope'"),
    ("man-goals-not-mapping", None, {"goals": "x"}, None,
     "malformed manifest goals (not a mapping)"),
    ("man-bad-key", None, {"goals": {"abc": {}}}, None,
     "malformed manifest goal key 'abc'"),
    ("man-unknown-goal", None, {"goals": {"99": {}}}, None,
     "manifest references unknown goal 99"),
    ("man-bad-entry", None, {"goals": {"1": "x"}}, None,
     "malformed manifest entry for goal 1"),
    ("man-unknown-field", None, {"goals": {"1": {"bogus": 1}}}, None,
     "manifest has unknown field 'bogus' for goal 1"),
    ("man-dep-str", None, {"goals": {"1": {"depends_on": "2"}}}, None,
     "malformed manifest depends_on for goal 1"),
    ("man-dep-bool", None, {"goals": {"1": {"depends_on": [True]}}}, None,
     "malformed manifest depends_on for goal 1"),
    ("man-group-int", None, {"goals": {"1": {"group": 123}}}, None,
     "malformed manifest group for goal 1"),
    ("man-conflict-dep", None, {"goals": {"1": {"depends_on": [3]}}}, None,
     "manifest conflict on 'depends_on'"),
    ("man-conflict-group", None, {"goals": {"1": {"group": "zz"}}}, None,
     "manifest conflict on 'group'"),
    ("man-conflict-done", None, {"goals": {"1": {"done_when": "make"}}}, None,
     "manifest conflict on 'done_when'"),
]

# ---- unicode / encoding (4) ----
FIXTURES += [
    ("uni-bom", "\ufeffObjective: x\n\nDevelopment rules:\n- r\n\nGoal 1: T\nb\n",
     None, None, "missing 'Objective:' section"),
    ("uni-zwsp-header", "Objective\u200b: x\n\nDevelopment rules:\n- r\n\nGoal 1: T\nb\n",
     None, None, "missing 'Objective:' section"),
    ("uni-fullwidth-goal", "Objective: x\n\nDevelopment rules:\n- r\n\n\uff27oal 1: T\nb\n",
     None, None, "malformed rule line"),
    ("uni-nbsp-obj", "Objective\u00a0: x\n\nDevelopment rules:\n- r\n\nGoal 1: T\nb\n",
     None, None, "missing 'Objective:' section"),
    ("hdr-trailing-spaces",
     "Objective: x\n\nDevelopment rules:\n- r\n\nNotes:   \n\nGoal 1: T\nb\n",
     None, None, "unknown section header 'Notes:'"),
    ("dep-space-num", v("Depends-On: 2", "Depends-On: 1 2"),
     None, None, "malformed depends-on value '1 2'"),
    ("man-dep-float", None, {"goals": {"1": {"depends_on": [2.0]}}},
     None, "malformed manifest depends_on for goal 1"),
]

# ---- validate_parsed fixtures (37) ----
# Built by mutating a valid parsed dict. kind="vp-dict" routes to
# validate_parsed instead of parse_workorder.


def _valid_dict():
    pw, errs = parse_workorder(BASE)
    assert pw is not None, errs
    return pw.to_dict()


def _mut(fn):
    d = _valid_dict()
    fn(d)
    return d


VP_FIXTURES = [
    # (name, dict-or-special, expected_substring)
    ("vp-not-mapping", "x", "workorder: not a mapping"),
    ("vp-empty", {}, "missing field"),
    ("vp-unknown-field", _mut(lambda d: d.update(zzz=1)), "unknown field 'zzz'"),
    ("vp-missing-goals", _mut(lambda d: d.pop("goals")), "missing field 'goals'"),
    ("vp-bad-schema", _mut(lambda d: d.update(schema="x")), "unknown schema"),
    ("vp-bad-woid", _mut(lambda d: d.update(work_order_id="bad")),
     "malformed work_order_id"),
    ("vp-empty-objective", _mut(lambda d: d.update(objective="")),
     "empty objective"),
    ("vp-long-objective", _mut(lambda d: d.update(objective="x" * 5000)),
     "objective exceeds"),
    ("vp-rules-str", _mut(lambda d: d.update(development_rules="x")),
     "must be a list of non-empty strings"),
    ("vp-rules-empty-item", _mut(lambda d: d.update(development_rules=[""])),
     "must be a list of non-empty strings"),
    ("vp-rules-long", _mut(lambda d: d.update(development_rules=["x" * 5000])),
     "development rules exceed"),
    ("vp-bad-sha", _mut(lambda d: d.update(source_sha256="xyz")),
     "malformed source_sha256"),
    ("vp-empty-createdby", _mut(lambda d: d.update(created_by="")),
     "empty created_by"),
    ("vp-blank-createdby", _mut(lambda d: d.update(created_by="   ")),
     "empty created_by"),
    ("vp-bad-createdat", _mut(lambda d: d.update(created_at="tomorrow")),
     "malformed created_at"),
    ("vp-bad-createdat2", _mut(lambda d: d.update(created_at="2026-10-09 12:00:00")),
     "malformed created_at"),
    ("vp-zero-goals", _mut(lambda d: d.update(goals=[])), "zero goals"),
    ("vp-goals-str", _mut(lambda d: d.update(goals="x")), "zero goals"),
    ("vp-goal-not-mapping", _mut(lambda d: d.update(goals=["x"])),
     "goal is not a mapping"),
    ("vp-goal-missing-title", _mut(lambda d: d["goals"][0].pop("title")),
     "missing field 'title'"),
    ("vp-goal-unknown-field", _mut(lambda d: d["goals"][0].update(zzz=1)),
     "unknown field 'zzz'"),
    ("vp-goal-n-zero", _mut(lambda d: d["goals"][0].update(n=0)),
     "'n' must be a positive i64"),
    ("vp-goal-n-str", _mut(lambda d: d["goals"][0].update(n="1")),
     "'n' must be a positive i64"),
    ("vp-goal-n-bool", _mut(lambda d: d["goals"][0].update(n=True)),
     "'n' must be a positive i64"),
    ("vp-goal-n-huge", _mut(lambda d: d["goals"][0].update(n=2 ** 63)),
     "'n' must be a positive i64"),
    ("vp-goal-empty-type", _mut(lambda d: d["goals"][0].update(type="")),
     "empty type"),
    ("vp-goal-int-type", _mut(lambda d: d["goals"][0].update(type=123)),
     "empty type"),
    ("vp-goal-int-title", _mut(lambda d: d["goals"][0].update(title=123)),
     "title must be a string"),
    ("vp-goal-list-body", _mut(lambda d: d["goals"][0].update(body=["x"])),
     "body must be a string"),
    ("vp-goal-long-body", _mut(lambda d: d["goals"][0].update(body="x" * 5000)),
     "body exceeds"),
    ("vp-goal-dep-str", _mut(lambda d: d["goals"][0].update(depends_on="2")),
     "depends_on must be a list of positive i64"),
    ("vp-goal-dep-zero", _mut(lambda d: d["goals"][0].update(depends_on=[0])),
     "depends_on must be a list of positive i64"),
    ("vp-goal-dep-bool", _mut(lambda d: d["goals"][0].update(depends_on=[True])),
     "depends_on must be a list of positive i64"),
    ("vp-goal-dep-huge", _mut(lambda d: d["goals"][0].update(depends_on=[2 ** 63])),
     "depends_on must be a list of positive i64"),
    ("vp-goal-int-group", _mut(lambda d: d["goals"][0].update(group=123)),
     "group must be a string or null"),
    ("vp-goal-dict-done", _mut(lambda d: d["goals"][0].update(done_when={})),
     "done_when must be a string or null"),
    ("vp-numbering-gap", _mut(lambda d: d["goals"][1].update(n=3)),
     "numbering not contiguous from 1"),
    ("vp-goal-n-neg", _mut(lambda d: d["goals"][0].update(n=-5)),
     "'n' must be a positive i64"),
]

assert len(FIXTURES) + len(VP_FIXTURES) == 150, (
    f"battery: got {len(FIXTURES) + len(VP_FIXTURES)}, want 150")


@pytest.mark.parametrize("name,text,manifest,known,expect", FIXTURES,
                         ids=[f[0] for f in FIXTURES])
def test_battery_parse_rejects(name, text, manifest, known, expect):
    """Malformed input -> (None, errors); the offending field is named."""
    kwargs = {}
    if manifest is not None:
        kwargs["manifest"] = manifest
    if known is not None:
        kwargs["known_types"] = known
    t = BASE if (text is None and manifest is not None) else text
    pw, errors = parse_workorder(t, **kwargs)  # must never raise
    assert pw is None, f"{name}: parsed but should reject"
    assert errors, f"{name}: no errors reported"
    assert any(expect in e for e in errors), (
        f"{name}: expected {expect!r} not named in {errors}")


@pytest.mark.parametrize("name,payload,expect", VP_FIXTURES,
                         ids=[f[0] for f in VP_FIXTURES])
def test_battery_validate_rejects(name, payload, expect):
    """Malformed record -> (False, errors); the offending field is named."""
    ok, errors = validate_parsed(payload)  # must never raise
    assert ok is False, f"{name}: validated but should reject"
    assert errors, f"{name}: no errors reported"
    assert any(expect in e for e in errors), (
        f"{name}: expected {expect!r} not named in {errors}")


def test_battery_never_raises_on_hostile_types():
    """Non-str / hostile inputs to parse_workorder never raise."""
    for hostile in (None, 0, 12.5, b"bytes", ["x"], {"a": 1}, object()):
        pw, errors = parse_workorder(hostile)
        assert pw is None and errors
    ok, errors = validate_parsed(object())
    assert ok is False and errors

