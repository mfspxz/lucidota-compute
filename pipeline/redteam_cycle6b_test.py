"""RED-TEAM CYCLE 6B -- deterministic grammar fuzz vs workorder.parse_workorder.

Lane 6B of the hardening loop vs ~/workspace/compute/pipeline/.
Fake/virtual only: 0 real provider calls.

Attacks (fixed seed 0xC60B; generator embedded below for reproducibility):
  1. token-soup grammar fuzz: 5000 hostile cases through parse_workorder.
     Invariants: NEVER raises (only (None, [errors]) / (parsed, []));
     every error names the offending construct; byte-identical output
     across 3 runs (determinism).
  2. error-message quality: no error string echoes hostile input
     unboundedly (clip: first 80 chars + marker).
  3. adversarial numbering: 2**63, negative, 0, duplicates,
     non-contiguous, out-of-order, same number twice w/ different bodies.
  4. manifest-vs-inline conflicts: every conflict -> plain error,
     never silent precedence.
  5. pipeline property: every VALID parse -> validate_parsed accepts and
     partition_checklist runs without raising.

Defects fixed this cycle (see workorder.py):
  C6B-001 [HIGH] 'Group : x' / 'Done-When : x' (space before colon) ->
      raw AttributeError escaped parse_workorder.
  C6B-002 [MED]  lone surrogate in otherwise-valid input -> raw
      UnicodeEncodeError escaped parse_workorder at text.encode().
  C6B-003 [MED]  _RE_GOAL quadratic backtracking on hostile input
      ('Goal 1' + 20KB spaces took 0.75s; 10MB would never finish).
  C6B-004 [MED]  unbounded input echo in error strings: a 10MB hostile
      line produced a 10,485,800-char error string.
"""

import random
import re
import time

import pytest

import workorder
from workorder import parse_workorder, validate_parsed
from partition import partition_checklist

SEED = 0xC60B
FIXED_TS = "2026-10-09T20:34:00+00:00"
N_HOSTILE = 5000
N_VALID = 300
MAX_ERR_CHARS = 256  # 80-char echo cap + construct name + marker, w/ margin

_CONSTRUCT_RE = re.compile(r"^(workorder:|goal )")


# ---------------------------------------------------------------------------
# Fixed-seed token-soup generator (reproducible corpus)
# ---------------------------------------------------------------------------

_GOAL_NUMS = ["0", "-1", "-0", "1", "2", "3", "07", "00", "+3", " 3", "3 ",
              "0x10", "1.5", "1_000", str(2**63), str(2**63 - 1),
              str(2**63 + 1), "9" * 19, "9" * 20, "9" * 5000,
              "\uFF11\uFF12", "\u0661\u0662", "\u00B3", "1\u200b2",
              "", "NaN", "inf"]
_TYPE_BRACKETS = ["", "[]", "[t]", "[inspect]", "[" + "a" * 100 + "]",
                  "[" + "b" * 10000 + "]", "[unclosed", "unclosed]", "[t]]",
                  "[[t]", "[ spaced ]", "[\t]", "[UPPER-1.x_y]", "[9]",
                  "[\ud800]", "[\x00]", "[]]", "[t] [u]"]
_TITLES = ["T", "", "x" * 100, "y" * 10000, "title: colon",
           "Goal 2: nested", "  spaced  ", "\ud800", "Ｔｉｔｌｅ",
           "tab\ttitle", "\x00null"]
_TRAILER_KEYS = ["Depends-On", "Group", "Done-When", "Note", "FOO",
                 "depends-on", "DEPENDS-ON", "group", "Group ", "Group\t",
                 "Done-When ", "X" * 500, "X" * 10000, "9lives", "-bad",
                 "_bad", "a:b"]
_TRAILER_VALS = ["2, 3", "", "a", "-1", "0", str(2**63), "9" * 5000,
                 "1.5", "0x2", " , , ", "\uFF11", "2;3", "\ud800",
                 "v" * 10000, "1,1,1", " 2 ", "2,", ",2", "2,,3"]
_NOISE = ["\x00", "\ud800", "\udc00", "\ufeff", "\u200b", "\u00a0",
          "Summary:", "Objective", "Objective ", "Goal", "Goal ", "Goal x:",
          "Goal 1", "Goal 1 [t]", "Goal 1 [t", "- ", "-", "   ", ":",
          "\uFF1A", "Goal\t1:\tt", "Development rules: x", "Objective : x",
          "Goal 1 :: T", "Goal 1: ", ":Goal 1: T", "Goals:", "Depends-On",
          "Group", "Done-When", "\r", "Goal\r1: T", "Goal 1:\rT"]
_BIGS = ["x" * 10000, " " * 10000, "Goal 1: " + "y" * 10000,
         "Goal 1" + " " * 8000, "- " + "r" * 10000, "z" * 10000,
         "Goal " + "9" * 5000 + ": T", "[" * 5000, "]" * 5000,
         "Depends-On: " + "9," * 3000]


def _rand_goal(r):
    n = r.choice(_GOAL_NUMS)
    br = r.choice(_TYPE_BRACKETS)
    title = r.choice(_TITLES)
    head = f"Goal {n}{br}: {title}"
    if r.random() < 0.05:
        head = r.choice(["Goal", "Goal ", f"Goal{n}:", "goal 1: T",
                         f"GOAL {n}: T", f"Goal\t{n}:\t{title}"])
    lines = [head]
    for _ in range(r.randint(0, 4)):
        c = r.random()
        if c < 0.3:
            k = r.choice(_TRAILER_KEYS)
            v = r.choice(_TRAILER_VALS)
            sep = r.choice([": ", ":", " : ", ":\t", " :"])
            lines.append(f"{k}{sep}{v}")
        elif c < 0.6:
            lines.append(r.choice(_NOISE + _BIGS + ["plain body line",
                                                   "body: with colon",
                                                   "- looks like rule"]))
        else:
            lines.append("body text " + r.choice(["", "x" * 200, "\ud800"]))
    return "\n".join(lines)


def _rand_text(r):
    parts = []
    c = r.random()
    if c < 0.85:
        parts.append("Objective:" + r.choice([" o", "", " " + "o" * 5000,
                                              "\ud800", "\x00", "\ufeff"]))
    elif c < 0.9:
        parts.append(r.choice(["objective: o", "Objective : o", "Objective",
                               "OBJECTIVE: o", ""]))
    if r.random() < 0.8:
        parts.append("")
        parts.append("Development rules:")
        for _ in range(r.randint(0, 3)):
            parts.append(r.choice(["- rule one", "- ", "-", "-" + "r" * 10000,
                                   "not a rule", "", "  - indented",
                                   "- \ud800", "- rule: colon"]))
    for _ in range(r.randint(0, 5)):
        parts.append("")
        parts.append(_rand_goal(r))
    if r.random() < 0.2:
        parts.append(r.choice(_NOISE + _BIGS))
    return "\n".join(parts)


def _rand_manifest(r):
    if r.random() < 0.5:
        return None
    m = {"goals": {}}
    if r.random() < 0.1:
        return r.choice([[], "x", {"bogus": 1}, {"goals": []},
                         {"goals": {"1": "nope"}},
                         {"goals": {"1": {"depends_on": "2"}}}])
    for _ in range(r.randint(1, 4)):
        key = r.choice(["1", "2", "99", "-1", "x", "9" * 5000, " 1 ",
                        1, 2**63, True, None])
        spec = {}
        if r.random() < 0.7:
            spec["depends_on"] = r.choice([[1], [2, 3], [], [2**63],
                                           ["a"], [True], [1.5], "x", None])
        if r.random() < 0.5:
            spec["group"] = r.choice(["g1", "", "g" * 5000, 123, None])
        if r.random() < 0.5:
            spec["done_when"] = r.choice(["make test", "", 4.5, None])
        if r.random() < 0.15:
            spec["bogus_field"] = 1
        m["goals"][key] = spec
    return m


def _rand_valid_text(r):
    """Weird-but-legal work order (valid parse expected). No surrogates.

    Returns (text, fillable): fillable = goal numbers with no inline
    Group/Done-When, safe for manifest fill without conflicts.
    """
    n_goals = r.randint(1, 5)
    parts = ["Objective: " + r.choice(["build the thing", "o" * 4096,
                                       "unicodé ✓ 目的"])]
    parts += ["", "Development rules:", "- rule one", "- rule two"]
    fillable = []
    for i in range(1, n_goals + 1):
        type_id = r.choice(["", "[inspect]", "[a-1.x_y]"])
        title = r.choice(["T", "title ✓", "t" * 200])
        parts += ["", f"Goal {i}{type_id}: {title}"]
        parts.append(r.choice(["short body", "b" * 4096, "line1\nline2",
                               "bod ✓ y"]))
        has_g = has_dw = False
        if i > 1 and r.random() < 0.5:
            deps = r.sample(range(1, i), r.randint(1, min(2, i - 1)))
            parts.append("Depends-On: " + ", ".join(map(str, deps)))
        if r.random() < 0.3:
            parts.append("Group: " + r.choice(["g1", "grp-✓"]))
            has_g = True
        if r.random() < 0.3:
            parts.append("Done-When: make test")
            has_dw = True
        if not has_g and not has_dw:
            fillable.append(i)
    return "\n".join(parts), fillable


def _rand_fill_manifest(r, fillable):
    """Manifest that only FILLS absent fields (no conflicts)."""
    if r.random() < 0.5 or not fillable:
        return None
    i = r.choice(fillable)
    return {"goals": {str(i): {"group": "manifest-group",
                               "done_when": "manifest done"}}}


# ---------------------------------------------------------------------------
# Attack 1+2+5: hostile soup, 5000 cases
# ---------------------------------------------------------------------------

def test_fuzz_never_raises_names_construct():
    r = random.Random(SEED)
    valid = 0
    for i in range(N_HOSTILE):
        text = _rand_text(r)
        manifest = _rand_manifest(r)
        try:
            pw, errs = parse_workorder(text, manifest=manifest,
                                       created_at=FIXED_TS)
        except BaseException as exc:  # noqa: BLE001
            pytest.fail(f"case {i}: parse_workorder raised "
                        f"{type(exc).__name__}: {exc}")
        if pw is None:
            assert errs, f"case {i}: (None, []) -- no errors reported"
            for e in errs:
                assert len(e) <= MAX_ERR_CHARS, (
                    f"case {i}: unbounded error echo ({len(e)} chars): "
                    f"{e[:120]}")
                assert _CONSTRUCT_RE.match(e), (
                    f"case {i}: error names no construct: {e[:120]}")
            continue
        # valid parse: determinism + pipeline property
        valid += 1
        assert errs == [], f"case {i}: valid parse with errors {errs}"
        snaps = [parse_workorder(text, manifest=manifest,
                                 created_at=FIXED_TS)[0].canonical_json()
                 for _ in range(3)]
        assert snaps[0] == snaps[1] == snaps[2], \
            f"case {i}: non-deterministic parse"
        ok, verrs = validate_parsed(pw)
        assert ok and verrs == [], \
            f"case {i}: validate_parsed rejects a valid parse: {verrs}"
        try:
            u1 = partition_checklist(pw.to_dict())
            u2 = partition_checklist(pw.to_dict())
        except BaseException as exc:  # noqa: BLE001
            pytest.fail(f"case {i}: partition_checklist raised "
                        f"{type(exc).__name__}: {exc}")
        assert u1 == u2, f"case {i}: partition_checklist non-deterministic"


# ---------------------------------------------------------------------------
# Attack 5 (valid-biased): weird-but-legal corpus through the pipeline
# ---------------------------------------------------------------------------

def test_fuzz_valid_pipeline_property():
    r = random.Random(SEED ^ 0x5A17)
    for i in range(N_VALID):
        text, fillable = _rand_valid_text(r)
        manifest = _rand_fill_manifest(r, fillable)
        pw, errs = parse_workorder(text, manifest=manifest,
                                   created_at=FIXED_TS)  # never raises
        assert pw is not None, f"case {i}: legal text rejected: {errs}"
        assert errs == []
        ok, verrs = validate_parsed(pw)  # never raises
        assert ok and verrs == [], f"case {i}: {verrs}"
        u1 = partition_checklist(pw.to_dict())  # never raises
        u2 = partition_checklist(pw.to_dict())
        assert u1 == u2
        snaps = [parse_workorder(text, manifest=manifest,
                                 created_at=FIXED_TS)[0].canonical_json()
                 for _ in range(3)]
        assert snaps[0] == snaps[1] == snaps[2]


# ---------------------------------------------------------------------------
# C6B-001: space-before-colon trailer (was AttributeError)
# ---------------------------------------------------------------------------

def _two_goals(trailer_line):
    return ("Objective: o\n\nDevelopment rules:\n- r\n\n"
            f"Goal 1: T\nbody\n{trailer_line}\n\nGoal 2: T\nbody\n")


@pytest.mark.parametrize("line,field,want", [
    ("Group : mygroup", "group", "mygroup"),
    ("Done-When : make test", "done_when", "make test"),
    ("Depends-On : 2", "depends_on", [2]),
    ("Group:\tmytab", "group", "mytab"),
])
def test_c6b001_spaced_colon_trailer(line, field, want):
    pw, errs = parse_workorder(_two_goals(line), created_at=FIXED_TS)
    assert pw is not None, f"plain errors expected, got raise-path: {errs}"
    assert errs == []
    assert getattr(pw.goals[0], field) == want


def test_c6b001_spaced_colon_empty_value():
    pw, errs = parse_workorder(_two_goals("Group :"), created_at=FIXED_TS)
    assert pw is None and errs
    assert any("empty group id" in e for e in errs)


# ---------------------------------------------------------------------------
# C6B-002: lone surrogate -> plain error (was UnicodeEncodeError)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("slot", [
    "Objective: o\ud800",
    "Objective: o\n\nDevelopment rules:\n- r\ud800",
    "Objective: o\n\nDevelopment rules:\n- r\n\nGoal 1: T\ud800\nb",
    "Objective: o\n\nDevelopment rules:\n- r\n\nGoal 1: T\nb\ud800",
])
def test_c6b002_lone_surrogate_plain_error(slot):
    text = slot + "\n\nGoal 1: T\nb\n" if "Goal 1" not in slot else slot + "\n"
    pw, errs = parse_workorder(text, created_at=FIXED_TS)
    assert pw is None and errs
    assert any("lone surrogate" in e for e in errs), errs


# ---------------------------------------------------------------------------
# C6B-003: _RE_GOAL linear + language-equivalent
# ---------------------------------------------------------------------------

_OLD_GOAL = re.compile(r"^Goal\s+(\d+)\s*(?:\[([^\]]*)\])?\s*:\s*(.*)$")


def _header_corpus(r):
    out = []
    for _ in range(2000):
        n = r.choice(_GOAL_NUMS)
        br = r.choice(_TYPE_BRACKETS)
        sp1 = " " * r.randint(0, 6)
        sp2 = " " * r.randint(0, 6)
        out.append(f"Goal{sp1 or ' '}{n}{br}{sp2}: title{r.choice(['', ' x'])}")
        out.append(f"Goal {n}" + " " * r.randint(0, 30))
        out.append(r.choice(_NOISE + _BIGS))
    return out


def test_c6b003_regex_language_equivalent():
    r = random.Random(SEED ^ 0x6003)
    for h in _header_corpus(r):
        mo, mn = _OLD_GOAL.match(h), workorder._RE_GOAL.match(h)
        assert (mo is None) == (mn is None), f"match divergence: {h[:60]!r}"
        if mo is not None:
            assert mo.groups() == mn.groups(), \
                f"group divergence: {h[:60]!r}"


def test_c6b003_regex_linear_time():
    line = "Goal 1" + " " * 100000  # old pattern: quadratic (~19s here)
    t0 = time.time()
    assert workorder._RE_GOAL.match(line) is None
    assert time.time() - t0 < 1.0, "goal-header match not linear"


# ---------------------------------------------------------------------------
# C6B-004: error echo bounded
# ---------------------------------------------------------------------------

def test_c6b004_long_line_bounded_error():
    big = "Goal " + "z" * (2 * 1024 * 1024)
    text = f"Objective: o\n\nDevelopment rules:\n- r\n\n{big}\n\nGoal 1: T\nb\n"
    pw, errs = parse_workorder(text, created_at=FIXED_TS)
    assert pw is None and errs
    assert max(len(e) for e in errs) <= MAX_ERR_CHARS
    assert any("malformed goal header" in e for e in errs)
    assert "[...truncated]" in " ".join(errs)


def test_c6b004_long_trailer_key_bounded():
    text = ("Objective: o\n\nDevelopment rules:\n- r\n\nGoal 1: T\n"
            + "X" * 10000 + ": v\n")
    pw, errs = parse_workorder(text, created_at=FIXED_TS)
    assert pw is None and errs
    assert max(len(e) for e in errs) <= MAX_ERR_CHARS
    assert any("unknown trailer key" in e for e in errs)


def test_c6b004_long_manifest_key_bounded():
    text = "Objective: o\n\nDevelopment rules:\n- r\n\nGoal 1: T\nb\n"
    pw, errs = parse_workorder(text, manifest={"goals": {"y" * 10000: {}}},
                               created_at=FIXED_TS)
    assert pw is None and errs
    assert max(len(e) for e in errs) <= MAX_ERR_CHARS


def test_c6b004_validate_echo_bounded():
    pw, _ = parse_workorder(
        "Objective: o\n\nDevelopment rules:\n- r\n\nGoal 1: T\nb\n",
        created_at=FIXED_TS)
    d = pw.to_dict()
    d["work_order_id"] = "w" * 100000
    d["goals"][0]["n"] = "n" * 100000
    ok, errs = validate_parsed(d)
    assert not ok and errs
    assert max(len(e) for e in errs) <= MAX_ERR_CHARS


# ---------------------------------------------------------------------------
# Attack 3: adversarial numbering
# ---------------------------------------------------------------------------

def _wo(goals):
    return parse_workorder(
        "Objective: o\n\nDevelopment rules:\n- r\n\n" + "\n\n".join(goals),
        created_at=FIXED_TS)


@pytest.mark.parametrize("goals,valid,expect", [
    (["Goal 9223372036854775808: T\nb"], False, "numeric contract violation"),
    # 2**63-1 IS a valid i64: accepted as a number, fails numbering instead
    (["Goal 9223372036854775807: T\nb"], False, "numbering must start at 1"),
    (["Goal -5: T\nb"], False, "malformed goal header"),
    (["Goal 0: T\nb"], False, "numeric contract violation"),
    (["Goal 1: T1\nb1", "Goal 1: T2\nb2"], False, "duplicate goal number"),
    (["Goal 1: T\nb", "Goal 3: T\nb"], False, "non-contiguous"),
    (["Goal 2: T\nb", "Goal 3: T\nb"], False, "must start at 1"),
    (["Goal 2: T\nb", "Goal 1: T\nb"], True, ""),
    (["Goal 1: T\nb", "Goal 02: T\nb"], True, ""),
])
def test_adversarial_numbering(goals, valid, expect):
    pw, errs = _wo(goals)
    assert (pw is not None) == valid, errs
    if not valid:
        assert any(expect in e for e in errs), errs
    else:
        assert [g.n for g in pw.goals] == [1] or \
            [g.n for g in pw.goals] == [1, 2]


# ---------------------------------------------------------------------------
# Attack 4: manifest-vs-inline conflicts at scale
# ---------------------------------------------------------------------------

_BASE2 = ["Goal 1: T\nbody\nDepends-On: 2\nGroup: g1\nDone-When: make a",
          "Goal 2: T\nbody"]


@pytest.mark.parametrize("field,value", [
    ("depends_on", [2, 3]), ("depends_on", []), ("depends_on", [1]),
    ("group", "g2"), ("group", ""), ("done_when", "make b"),
    ("done_when", ""),
])
def test_manifest_conflict_plain_error(field, value):
    pw, errs = parse_workorder(
        "Objective: o\n\nDevelopment rules:\n- r\n\n" + "\n\n".join(_BASE2),
        manifest={"goals": {"1": {field: value}}}, created_at=FIXED_TS)
    assert pw is None, "conflict must not parse"
    assert any("manifest conflict" in e and field in e for e in errs), errs


def test_manifest_agreement_and_fill_ok():
    text = "Objective: o\n\nDevelopment rules:\n- r\n\n" + "\n\n".join(_BASE2)
    # identical values: no conflict
    pw, errs = parse_workorder(
        text,
        manifest={"goals": {"1": {"depends_on": [2], "group": "g1",
                                  "done_when": "make a"}}},
        created_at=FIXED_TS)
    assert pw is not None and errs == []
    # fill absent fields: no conflict
    pw, errs = parse_workorder(
        text, manifest={"goals": {"2": {"group": "g9", "done_when": "x"}}},
        created_at=FIXED_TS)
    assert pw is not None and errs == []
    assert pw.goals[1].group == "g9"


def test_manifest_conflict_fuzz():
    r = random.Random(SEED ^ 0xC04F)
    text = "Objective: o\n\nDevelopment rules:\n- r\n\n" + "\n\n".join(_BASE2)
    inline = {"depends_on": [2], "group": "g1", "done_when": "make a"}
    n_conflict = n_malformed = 0
    for _ in range(300):
        spec = {}
        status = "agree"  # agree | conflict | malformed
        for f in ("depends_on", "group", "done_when"):
            if r.random() < 0.6:
                if f == "depends_on":
                    v = r.choice([[2], [1], [], [2, 3], "bogus", None, 1.5])
                else:
                    v = r.choice(["g1", "gX", "make a", "", ["bogus"],
                                  None, 4.5])
                spec[f] = v
                if v == inline[f]:
                    continue
                # None = absent for group/done_when; malformed for depends_on
                if v is None and f != "depends_on":
                    continue
                wellformed = (isinstance(v, list) if f == "depends_on"
                              else isinstance(v, str))
                if not wellformed:
                    status = "malformed"
                elif status != "malformed":
                    status = "conflict"
        pw, errs = parse_workorder(
            text, manifest={"goals": {"1": spec}}, created_at=FIXED_TS)
        if status == "conflict":
            n_conflict += 1
            assert pw is None, f"silent precedence: {spec}"
            assert any("manifest conflict" in e for e in errs), (spec, errs)
        elif status == "malformed":
            n_malformed += 1
            assert pw is None, f"malformed manifest parsed: {spec}"
            assert any("malformed manifest" in e for e in errs), (spec, errs)
        else:
            assert pw is not None, (spec, errs)
    assert n_conflict > 60 and n_malformed > 20  # fuzz hit both paths


# ---------------------------------------------------------------------------
# Determinism: byte-identical output across runs (fixed created_at)
# ---------------------------------------------------------------------------

def test_determinism_byte_identical():
    r = random.Random(SEED ^ 0xDE7)
    texts = [_rand_text(r) for _ in range(5)] + \
            [_rand_valid_text(r)[0] for _ in range(5)]
    for t in texts:
        outs = []
        for _ in range(3):
            pw, errs = parse_workorder(t, created_at=FIXED_TS)
            outs.append(pw.canonical_json() if pw else repr(errs))
        assert outs[0] == outs[1] == outs[2], "non-deterministic output"
