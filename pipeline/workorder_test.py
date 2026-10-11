"""PIPE-002 acceptance tests: work-order structural parser.

Run: cd ~/workspace/compute/pipeline && python3 -m pytest workorder_test.py -q
0 provider calls. No exceptions may leak from parse_workorder/validate_parsed.
"""

import json
import re

import pytest

from workorder import (
    ALLOWED_FIELDS,
    REQUIRED_FIELDS,
    SCHEMA_ID,
    TIER_VALIDATORS,
    WORKORDER_TEXT_SPEC,
    ParsedGoal,
    TypedWorkOrder,
    canonical_json,
    parse_workorder,
    tier3_eligible,
    validate_parsed,
    validate_tiering,
)

FIXED_TS = "2026-10-09T12:00:00Z"

VALID = """\
Objective: Implement the specified scheduler improvement.

Development rules:
- Preserve existing work.
- Reuse the existing stack.
- Keep deterministic logic deterministic.
- Do not exceed assigned resource limits.

Goal 1 [inspect]: Inspect provider adapter interfaces
Read adapters/nvidia.py and adapters/gemini.py.
Document the measured rate limits.

Goal 2 [implement]: Bounded concurrent dispatch
Depends-On: 1
Group: dispatch
Done-When: python3 -m pytest dispatch_test.py -q

Goal 3: Rate-limit enforcement
Add deterministic rate-limit enforcement using measured ceilings.
"""


def parse_ok(text=VALID, **kw):
    kw.setdefault("created_at", FIXED_TS)
    kw.setdefault("created_by", "tester")
    pw, errors = parse_workorder(text, **kw)
    assert errors == [], f"unexpected errors: {errors}"
    assert pw is not None
    return pw


def parse_err(text, needle, **kw):
    pw, errors = parse_workorder(text, **kw)
    assert pw is None, "expected parse failure"
    assert errors, "expected error strings"
    assert any(needle in e for e in errors), f"{needle!r} not in {errors}"
    return errors


# ---------------------------------------------------------------- valid shapes

def test_valid_minimal_parses():
    # CHANGE-DETECTION: pins exact parse output shape; update freely on behavior change; never cite as proof
    pw = parse_ok()
    d = pw.to_dict()
    assert d["schema"] == SCHEMA_ID
    assert d["work_order_id"].startswith("wo-")
    assert len(d["work_order_id"]) == 15
    assert d["objective"] == "Implement the specified scheduler improvement."
    assert d["development_rules"] == [
        "Preserve existing work.",
        "Reuse the existing stack.",
        "Keep deterministic logic deterministic.",
        "Do not exceed assigned resource limits.",
    ]
    assert [g["n"] for g in d["goals"]] == [1, 2, 3]
    assert d["goals"][0]["type"] == "inspect"
    assert d["goals"][2]["type"] == "generic"  # default when omitted
    assert d["goals"][1]["depends_on"] == [1]
    assert d["goals"][1]["group"] == "dispatch"
    assert d["goals"][1]["done_when"] == "python3 -m pytest dispatch_test.py -q"
    assert d["goals"][0]["done_when"] is None
    assert d["created_by"] == "tester"
    assert d["created_at"] == FIXED_TS
    assert re.fullmatch(r"[0-9a-f]{64}", d["source_sha256"])


def test_byte_stable():
    a = parse_ok().canonical_json()
    b = parse_ok().canonical_json()
    assert a == b
    # work_order_id is content-derived: same text -> same id
    assert parse_ok().work_order_id == parse_ok().work_order_id
    # canonical JSON round-trips through validate_parsed
    ok, errs = validate_parsed(json.loads(a))
    assert ok, errs


def test_multiline_objective_verbatim():
    text = ("Objective: Line one.\nLine two stays verbatim.\n\n"
            "Development rules:\n- R.\n\nGoal 1: T\n")
    pw = parse_ok(text)
    assert pw.objective == "Line one.\nLine two stays verbatim."


def test_goal_body_verbatim():
    pw = parse_ok()
    assert "Read adapters/nvidia.py" in pw.goals[0].body
    assert "measured rate limits." in pw.goals[0].body


def test_created_by_at_recorded():
    # CHANGE-DETECTION: pins metadata fields; update freely on behavior change; never cite as proof
    pw = parse_ok(created_by="zack", created_at="2026-01-02T03:04:05+00:00")
    assert pw.created_by == "zack"
    assert pw.created_at == "2026-01-02T03:04:05+00:00"


def test_known_types_accepts_registered():
    pw = parse_ok(known_types=frozenset({"inspect", "implement"}))
    assert pw.goals[0].type == "inspect"


def test_manifest_adopted():
    manifest = {"goals": {"3": {"depends_on": [1, 2], "group": "g3"}}}
    pw = parse_ok(manifest=manifest)
    g3 = pw.goals[2].to_dict()
    assert g3["depends_on"] == [1, 2]
    assert g3["group"] == "g3"


def test_manifest_equal_values_no_conflict():
    manifest = {"goals": {"2": {"depends_on": [1], "group": "dispatch",
                                 "done_when": "python3 -m pytest dispatch_test.py -q"}}}
    pw = parse_ok(manifest=manifest)  # identical to inline: no conflict
    assert pw.goals[1].depends_on == [1]


def test_spec_documents_grammar():
    # CHANGE-DETECTION: pins spec doc content; update freely on behavior change; never cite as proof
    for token in ("Objective:", "Development rules:", "Goal <N>",
                  "Depends-On:", "Group:", "Done-When:", "i64"):
        assert token in WORKORDER_TEXT_SPEC


def test_required_allowed_fields_present():
    # CHANGE-DETECTION: pins field vocabulary; update freely on behavior change; never cite as proof
    assert set(REQUIRED_FIELDS["typed-work-order"]) == {
        "schema", "work_order_id", "objective", "development_rules",
        "goals", "source_sha256", "created_by", "created_at"}
    assert set(REQUIRED_FIELDS["goal"]) == {
        "n", "type", "title", "body", "depends_on", "group", "done_when"}
    assert set(ALLOWED_FIELDS["typed-work-order"]) >= set(
        REQUIRED_FIELDS["typed-work-order"])


# ---------------------------------------------------------------- malformed

def test_empty_input():
    parse_err("   \n  ", "workorder: empty input")


def test_missing_objective_section():
    parse_err("Development rules:\n- R.\n\nGoal 1: T\n",
              "workorder: missing 'Objective:' section")


def test_empty_objective():
    parse_err("Objective:   \n\nDevelopment rules:\n- R.\n\nGoal 1: T\n",
              "workorder: empty objective")


def test_zero_goals():
    parse_err("Objective: X.\n\nDevelopment rules:\n- R.\n",
              "workorder: zero goals")


def test_missing_development_rules_section():
    parse_err("Objective: X.\n\nGoal 1: T\n",
              "workorder: missing 'Development rules:' section")


def test_numbering_must_start_at_1():
    parse_err("Objective: X.\n\nDevelopment rules:\n- R.\n\nGoal 2: T\n",
              "workorder: numbering must start at 1")


def test_non_contiguous_numbering():
    text = ("Objective: X.\n\nDevelopment rules:\n- R.\n\n"
            "Goal 1: A\n\nGoal 3: B\n")
    parse_err(text, "workorder: non-contiguous numbering (missing goal 2)")


def test_duplicate_goal_number():
    text = ("Objective: X.\n\nDevelopment rules:\n- R.\n\n"
            "Goal 1: A\n\nGoal 1: B\n")
    parse_err(text, "goal 1: duplicate goal number")


def test_unknown_trailer_key():
    text = ("Objective: X.\n\nDevelopment rules:\n- R.\n\n"
            "Goal 1: T\nOwner: alice\n")
    parse_err(text, "goal 1: unknown trailer key 'Owner'")


def test_depends_on_unknown_goal():
    text = ("Objective: X.\n\nDevelopment rules:\n- R.\n\n"
            "Goal 1: T\nDepends-On: 7\n")
    parse_err(text, "goal 1: depends-on unknown goal 7")


def test_self_dependency():
    text = ("Objective: X.\n\nDevelopment rules:\n- R.\n\n"
            "Goal 1: T\nDepends-On: 1\n")
    parse_err(text, "goal 1: depends-on itself")


def test_malformed_goal_header_no_number():
    text = "Objective: X.\n\nDevelopment rules:\n- R.\n\nGoal : T\n"
    parse_err(text, "workorder: malformed goal header")


def test_malformed_goal_header_bad_number():
    text = "Objective: X.\n\nDevelopment rules:\n- R.\n\nGoal two: T\n"
    parse_err(text, "workorder: malformed goal header")


def test_unknown_section_header_typo():
    text = ("Objective: X.\n\nDevlopment rules:\n- R.\n\nGoal 1: T\n")
    parse_err(text, "workorder: unknown section header 'Devlopment rules:'")


def test_malformed_depends_on_value():
    text = ("Objective: X.\n\nDevelopment rules:\n- R.\n\n"
            "Goal 1: T\nDepends-On: a, 2\n")
    parse_err(text, "goal 1: malformed depends-on value 'a'")


def test_wrong_case_trailer_is_error_not_guess():
    # 'depends-on:' is ambiguous intent -> error, never silently accepted.
    text = ("Objective: X.\n\nDevelopment rules:\n- R.\n\n"
            "Goal 1: T\ndepends-on: 2\n\nGoal 2: U\n")
    parse_err(text, "goal 1: unknown trailer key 'depends-on'")


def test_duplicate_trailer():
    text = ("Objective: X.\n\nDevelopment rules:\n- R.\n\n"
            "Goal 1: T\nGroup: a\nGroup: b\n")
    parse_err(text, "goal 1: duplicate trailer 'Group'")


def test_empty_title():
    text = "Objective: X.\n\nDevelopment rules:\n- R.\n\nGoal 1:   \n"
    parse_err(text, "goal 1: empty title")


def test_empty_group_id():
    text = ("Objective: X.\n\nDevelopment rules:\n- R.\n\n"
            "Goal 1: T\nGroup:   \n")
    parse_err(text, "goal 1: empty group id")


def test_manifest_conflict_inline_vs_manifest():
    manifest = {"goals": {"2": {"depends_on": [3]}}}
    text = ("Objective: X.\n\nDevelopment rules:\n- R.\n\n"
            "Goal 1: A\n\nGoal 2: B\nDepends-On: 1\n\nGoal 3: C\n")
    parse_err(text, "goal 2: manifest conflict on 'depends_on'",
              manifest=manifest)


def test_manifest_references_unknown_goal():
    parse_err(VALID, "workorder: manifest references unknown goal 9",
              manifest={"goals": {"9": {"group": "g"}}},
              created_at=FIXED_TS)


def test_manifest_malformed():
    parse_err(VALID, "workorder: malformed manifest",
              manifest="not-a-dict", created_at=FIXED_TS)


def test_unknown_type_names_it_and_says_register():
    parse_err(VALID, "goal 1: unknown type 'inspect' (register it first)",
              known_types=frozenset({"generic"}), created_at=FIXED_TS)


def test_malformed_type_id():
    text = ("Objective: X.\n\nDevelopment rules:\n- R.\n\n"
            "Goal 1 [bad type!]: T\n")
    parse_err(text, "goal 1: malformed type id 'bad type!'")


def test_objective_too_long():
    text = ("Objective: " + "x" * 4097 + "\n\nDevelopment rules:\n- R.\n\n"
            "Goal 1: T\n")
    parse_err(text, "workorder: objective exceeds 4096 chars")


def test_goal_body_too_long():
    text = ("Objective: X.\n\nDevelopment rules:\n- R.\n\n"
            "Goal 1: T\n" + "y" * 4097 + "\n")
    parse_err(text, "goal 1: body exceeds 4096 chars")


def test_goal_number_i64_violation():
    text = ("Objective: X.\n\nDevelopment rules:\n- R.\n\n"
            "Goal 99999999999999999999999: T\n")
    parse_err(text, "numeric contract violation")


def test_malformed_rule_line():
    text = "Objective: X.\n\nDevelopment rules:\nThis is not a bullet.\n\nGoal 1: T\n"
    parse_err(text, "workorder: malformed rule line")


# ---------------------------------------------------------------- validate_parsed

def test_validate_parsed_accepts_good_record():
    pw = parse_ok()
    ok, errs = validate_parsed(pw)
    assert ok and errs == []
    ok2, errs2 = validate_parsed(pw.to_dict())
    assert ok2 and errs2 == []


def test_validate_parsed_rejects_unknown_field():
    d = parse_ok().to_dict()
    d["verdict"] = "ESTABLISHED"  # forbidden: acceptance is not a parse product
    ok, errs = validate_parsed(d)
    assert not ok
    assert any("unknown field 'verdict'" in e for e in errs)


def test_rejects_unknown_goal_field():
    d = parse_ok().to_dict()
    d["goals"][0]["budget"] = 999  # forbidden: workers never set budgets
    ok, errs = validate_parsed(d)
    assert not ok
    assert any("unknown field 'budget'" in e for e in errs)


def test_validate_parsed_rejects_wrong_schema():
    d = parse_ok().to_dict()
    d["schema"] = "lucidota-sched/1#task-manifest"
    ok, errs = validate_parsed(d)
    assert not ok
    assert any("unknown schema" in e for e in errs)


def test_validate_parsed_rejects_bad_work_order_id():
    d = parse_ok().to_dict()
    d["work_order_id"] = "WO-123"
    ok, errs = validate_parsed(d)
    assert not ok
    assert any("malformed work_order_id" in e for e in errs)


def test_validate_parsed_rejects_unresolved_depends_on():
    d = parse_ok().to_dict()
    d["goals"][0]["depends_on"] = [42]
    ok, errs = validate_parsed(d)
    assert not ok
    assert any("depends-on unknown goal 42" in e for e in errs)


def test_validate_parsed_rejects_bad_created_at():
    d = parse_ok().to_dict()
    d["created_at"] = "yesterday"
    ok, errs = validate_parsed(d)
    assert not ok
    assert any("malformed created_at" in e for e in errs)


def test_validate_parsed_rejects_missing_field():
    d = parse_ok().to_dict()
    del d["objective"]
    ok, errs = validate_parsed(d)
    assert not ok
    assert any("missing field 'objective'" in e for e in errs)


def test_validate_parsed_never_raises():
    ok, errs = validate_parsed(None)
    assert not ok and errs
    ok, errs = validate_parsed("not a record")
    assert not ok and errs
    ok, errs = validate_parsed({"schema": SCHEMA_ID})
    assert not ok and errs  # missing fields, no exception


def test_validate_parsed_rejects_bool_as_int():
    d = parse_ok().to_dict()
    d["goals"][0]["n"] = True  # bool is not an i64
    ok, errs = validate_parsed(d)
    assert not ok


# ---------------------------------------------------------------- tier validators

def test_tier3_eligible_standalone():
    g = ParsedGoal(n=1, type="generic", title="T", body="b")
    assert tier3_eligible(g) is True
    assert tier3_eligible(g.to_dict()) is True


def test_tier3_eligible_dependent_or_grouped_is_false():
    dep = ParsedGoal(n=1, type="generic", title="T", body="b", depends_on=[2])
    grp = ParsedGoal(n=2, type="generic", title="T", body="b", group="g")
    assert tier3_eligible(dep) is False
    assert tier3_eligible(grp) is False


def test_validate_tiering_ok():
    pw = parse_ok()
    ok, errs = validate_tiering(pw)
    assert ok and errs == []


def test_validate_tiering_catches_bad_numbering():
    d = parse_ok().to_dict()
    d["goals"][1]["n"] = 9
    ok, errs = validate_tiering(d)
    assert not ok
    assert any("contiguous" in e for e in errs)


def test_tier_validators_registry():
    # CHANGE-DETECTION: pins registry membership; update freely on behavior change; never cite as proof
    assert set(TIER_VALIDATORS) == {"tier3_eligible", "validate_tiering"}


# ---------------------------------------------------------------- static check

def test_no_model_call_imports():
    import pathlib
    src = pathlib.Path(__file__).with_name("workorder.py").read_text()
    lowered = src.lower()
    providers = ["openai", "anthropic", "generativeai", "vertexai", "nvidia",
                 "deepseek", "mistral", "openrouter", "litellm", "langchain",
                 "transformers", "huggingface", "groq", "together", "cohere",
                 "replicate", "ollama", "bedrock"]
    hits = [p for p in providers
            if re.search(r"\b" + re.escape(p) + r"\b", lowered)]
    assert not hits, f"model-call references in module: {hits}"
    assert "import requests" not in lowered  # no network calls at all


# ---------------------------------------------------------------------------
# MEDIUM 2026-10-10: Max-Provider-Calls work-order directive
# ---------------------------------------------------------------------------

_WO_BUDGET = """Objective: Budgeted work.

Max-Provider-Calls: 4

Development rules:
- Deterministic only.

Goal 1 [implement]: one.
Done-When: one done
"""


def _parse(text):
    from workorder import parse_workorder
    return parse_workorder(text, created_by="test")


def test_max_provider_calls_parsed():
    # CHANGE-DETECTION: pins budget-directive parse shape; update freely on behavior change; never cite as proof
    pw, errors = _parse(_WO_BUDGET)
    assert errors == []
    assert pw is not None
    assert pw.max_provider_calls == 4
    assert pw.to_dict()["max_provider_calls"] == 4


def test_max_provider_calls_absent_is_none():
    # CHANGE-DETECTION: pins absent-is-None; update freely on behavior change; never cite as proof
    text = _WO_BUDGET.replace("\nMax-Provider-Calls: 4\n", "\n")
    pw, errors = _parse(text)
    assert errors == []
    assert pw is not None and pw.max_provider_calls is None


def test_max_provider_calls_rejects_nonpositive():
    for bad in ("0", "-3", "abc", "4.5", ""):
        text = _WO_BUDGET.replace("Max-Provider-Calls: 4",
                                  f"Max-Provider-Calls: {bad}")
        pw, errors = _parse(text)
        assert pw is None or errors, f"value {bad!r} must be rejected"


def test_max_provider_calls_rejects_duplicate():
    text = _WO_BUDGET.replace(
        "Max-Provider-Calls: 4\n",
        "Max-Provider-Calls: 4\nMax-Provider-Calls: 2\n")
    pw, errors = _parse(text)
    assert errors and any("duplicate" in e for e in errors)


def test_max_provider_calls_validated():
    from workorder import validate_parsed
    pw, errors = _parse(_WO_BUDGET)
    assert errors == []
    ok, verrs = validate_parsed(pw)
    assert ok and verrs == []
    d = pw.to_dict()
    d["max_provider_calls"] = -1
    ok2, verrs2 = validate_parsed(d)
    assert not ok2 and any("max_provider_calls" in e for e in verrs2)


# ---------------------------------------------------------------------------
# MED 2026-10-10: Deterministic / Artifact-File goal trailers
# ---------------------------------------------------------------------------

_WO_DET = """Objective: Deterministic unit proof.

Development rules:
- Deterministic only.

Goal 1 [implement]: hand-written widget.
Deterministic: true
Artifact-File: sub/widget.py
Done-When: widget exists

Goal 2 [implement]: normal widget.
Done-When: normal exists
"""


def test_deterministic_trailers_parsed():
    # CHANGE-DETECTION: pins trailer parse shape; update freely on behavior change; never cite as proof
    pw, errors = _parse(_WO_DET)
    assert errors == []
    assert pw is not None
    g1, g2 = pw.goals
    assert g1.deterministic is True and g1.artifact_file == "sub/widget.py"
    assert g2.deterministic is False and g2.artifact_file is None
    d = pw.to_dict()["goals"][0]
    assert d["deterministic"] is True and d["artifact_file"] == "sub/widget.py"


def test_deterministic_requires_artifact_file():
    text = _WO_DET.replace("Artifact-File: sub/widget.py\n", "")
    pw, errors = _parse(text)
    assert errors and any("Artifact-File" in e for e in errors)


def test_artifact_file_without_deterministic_rejected():
    text = _WO_DET.replace("Deterministic: true\n", "")
    pw, errors = _parse(text)
    assert errors and any("meaningless" in e for e in errors)


def test_deterministic_bad_value_rejected():
    text = _WO_DET.replace("Deterministic: true", "Deterministic: yes")
    pw, errors = _parse(text)
    assert errors and any("Deterministic" in e for e in errors)


def test_deterministic_validated():
    from workorder import validate_parsed
    pw, errors = _parse(_WO_DET)
    assert errors == []
    ok, verrs = validate_parsed(pw)
    assert ok and verrs == []
    d = pw.to_dict()
    d["goals"][0]["deterministic"] = "true"
    ok2, verrs2 = validate_parsed(d)
    assert not ok2 and any("deterministic" in e for e in verrs2)
    d["goals"][0]["deterministic"] = True
    d["goals"][0]["artifact_file"] = None
    ok3, verrs3 = validate_parsed(d)
    assert not ok3 and any("artifact_file" in e for e in verrs3)


# ---------------------------------------------------------------------------
# MEDIUM J-015 (2026-10-10): budget directive parses case-insensitively;
# near-miss variants fail closed instead of being silently absorbed into
# objective prose (where they would ship to the provider unenforced).
# ---------------------------------------------------------------------------

def _budget_variant(line):
    return _WO_BUDGET.replace("Max-Provider-Calls: 4", line)


def test_j015_lowercase_directive_parses():
    pw, errors = _parse(_budget_variant("max-provider-calls: 4"))
    assert errors == [], errors
    assert pw is not None and pw.max_provider_calls == 4


def test_j015_mixed_case_directive_parses():
    pw, errors = _parse(_budget_variant("MAX-PROVIDER-CALLS: 7"))
    assert errors == [], errors
    assert pw is not None and pw.max_provider_calls == 7


def test_j015_trailing_prose_fails_closed():
    pw, errors = _parse(_budget_variant("Max-Provider-Calls: 4 please"))
    assert errors, "trailing prose must be a hard error, not silent prose"
    assert any("malformed 'Max-Provider-Calls:'" in e for e in errors), errors
    assert pw is None or pw.max_provider_calls is None


def test_j015_near_miss_not_in_objective():
    # The directive text must not leak into the objective prose: an author
    # who believes a cap is active while the driver enforces nothing is
    # the J-015 hazard.
    pw, errors = _parse(_budget_variant("Max-Provider-Calls: 4 please"))
    assert errors
    if pw is not None:
        assert "Max-Provider-Calls" not in (pw.objective or "")


def test_j015_determinism_conflict_fails(tmp_path=None):
    # MED track-g cycle 5: Deterministic:true + Depends-On was silently
    # ignored at T2 (placeholder sealed as the artifact). Parse-time
    # rejection: fail loud, not silent.
    text = """Objective: Deterministic drill.

Development rules:
- Deterministic only.

Goal 1 [implement]: one.
Done-When: one done

Goal 2 [implement]: two.
Deterministic: true
Artifact-File: det-src/two.py
Depends-On: 1
Done-When: two done
"""
    pw, errors = _parse(text)
    assert any("Deterministic: true' cannot combine with 'Depends-On'" in e
               for e in errors), errors
