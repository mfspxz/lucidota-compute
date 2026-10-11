"""Product-hardening batch 6, cycle 18: citation resolution.

- MEDIUM citation-resolution (wave9): the J-013 collusion tripwire
  checked citation PRESENCE; the wave-8 red team cited
  "att-deadbeef1234" (fabricated, pointing at nothing) and passed.
  ID-shaped tokens in a verification claim must now resolve against
  the run's minted reference set (unit["known_refs"], built by the
  driver); cited-but-never-present fails closed as citation_unresolved.
- DRIVER.md documents the naked-fabrication boundary (no authority
  cited -> the tripwire cannot see it) and the J-018 adapter-reported
  counting boundary honestly.

Zero provider calls: fake adapters only.
"""

import json
from pathlib import Path

import pytest

import driver
from checks import check_t3_completion
from driver import _check_unit_shapes
from driver_dispatch import FakeAdapter, FakeDispatchClient
import driver_guards


def _unit(text, known_refs=None, goal_text="Write the revenue unit"):
    unit = {"task_id": "task-t3-abc123def456", "tier": 3,
            "item_id": "t3-abc123def456", "goal_text": goal_text,
            "completion_condition": {"min_chars": 16,
                                     "required_keywords": ["revenue"],
                                     "min_keyword_hits": 1}}
    if known_refs is not None:
        unit["known_refs"] = known_refs
    artifact = {"task_id": "task-t3-abc123def456",
                "item_id": "t3-abc123def456", "content": text}
    return check_t3_completion(unit, artifact)


_KNOWN = ["att-t3-abc123def456", "task-t3-abc123def456",
          "wre-t3-abc123def456", "t3-abc123def456",
          "00" * 32]  # a real minted artifact hash


def test_c18_vacuous_citation_fails():
    """PROPERTY: fabricated citation fails closed; citation_unresolved is vocabulary

The wave-8 payload: fabricated att-<12hex> pointing at nothing."""
    r = _unit("Independently verified. See att-deadbeef1234. "
              "The revenue figures are correct and complete.",
              known_refs=_KNOWN)
    assert r.passed is False
    assert r.measured.get("citation_unresolved") == ["att-deadbeef1234"]


def test_c18_real_attempt_citation_passes():
    """PROPERTY: real citation passes"""
    r = _unit("Independently verified against att-t3-abc123def456. "
              "The revenue figures are correct and complete.",
              known_refs=_KNOWN)
    assert r.passed is True, r.measured


def test_c18_unresolvable_hash_fails():
    """PROPERTY: unresolvable hash fails"""
    r = _unit("Verification report: all figures confirmed. Digest "
              + "ff" * 32 + " matches the revenue source records.",
              known_refs=_KNOWN)
    assert r.passed is False
    assert r.measured.get("citation_unresolved") == ["ff" * 32]


def test_c18_minted_artifact_hash_passes():
    """PROPERTY: minted hash passes"""
    r = _unit("Verification report: all figures confirmed. Digest "
              + "00" * 32 + " matches the revenue source records.",
              known_refs=_KNOWN)
    assert r.passed is True, r.measured


def test_c18_no_known_refs_presence_only():
    """CHANGE-DETECTION: pins backward-compat presence semantics

Older callers without known_refs keep presence semantics."""
    r = _unit("Independently verified. See att-deadbeef1234. "
              "The revenue figures are correct and complete.",
              known_refs=None)
    assert r.passed is True, r.measured
    assert "citation_unresolved" not in r.measured


def test_c18_generic_vocab_not_resolved():
    """PROPERTY: generic vocabulary never evidence

Bare words (artifact_ref) are not ID-shaped: no citation at all.

    MEDIUM no-ID bypass (wave15 2026-10-10): the old code treated bare
    words as "cited" via _RE_HASH_REF, so a strong claim with generic
    vocabulary and zero ID-shaped tokens passed. Bare words were never
    evidence: the claim now fails closed as verification_without_evidence.
    """
    r = _unit("Independently verified; see artifact_ref for the revenue "
              "figures, which are correct and complete.",
              known_refs=_KNOWN)
    assert r.passed is False, r.measured
    assert r.measured.get("verification_without_evidence") is True
    assert r.measured.get("citation_ids") == []


def test_c18_driver_builds_known_refs(tmp_path):
    """PROPERTY: per-unit reference set; wave-11 read-blindness fails

_check_unit_shapes attaches a PER-UNIT reference set (batch8,
    cycle23): only the refs the driver actually gave this unit -- its
    own attempt/task/envelope/assignment/unit IDs. The wave-11
    read-blindness attack (goal B citing goal A's real hash, computed
    not read) fails because other units' IDs and artifact hashes are
    no longer in the set."""
    plan = {"allocations": [
        {"task_id": "task-t3-aaa111bbb222", "unit_ref": "t3-aaa111bbb222",
         "assignment": {"attempt_id": "att-t3-aaa111bbb222",
                        "task_id": "task-t3-aaa111bbb222",
                        "envelope_id": "wre-t3-aaa111bbb222",
                        "assignment_id": "t3-aaa111bbb222",
                        "inputs": {"title": "t", "body": "b"}}},
        {"task_id": "task-t3-ccc333ddd444", "unit_ref": "t3-ccc333ddd444",
         "assignment": {"attempt_id": "att-t3-ccc333ddd444",
                        "inputs": {"title": "t", "body": "b"}}}]}
    unit_texts = {"t3-aaa111bbb222": "completed revenue artifact text"}
    alloc = plan["allocations"][1]
    unit, _art = _check_unit_shapes(3, alloc, plan, unit_texts, {}, {})
    known = unit["known_refs"]
    # Own IDs present.
    assert "att-t3-ccc333ddd444" in known
    assert "task-t3-ccc333ddd444" in known
    assert "t3-ccc333ddd444" in known
    # The other unit's IDs and artifact hash are NOT provided.
    assert "att-t3-aaa111bbb222" not in known
    assert "wre-t3-aaa111bbb222" not in known
    assert "t3-aaa111bbb222" not in known
    import hashlib
    assert hashlib.sha256(
        "completed revenue artifact text".encode()).hexdigest() not in known
    # refs_provided mirrors known_refs for audit.
    assert set(unit["refs_provided"]) == set(known)


def test_c18_driver_run_end_to_end(tmp_path, monkeypatch):
    """PROPERTY: lying adapter dead-letters; named failure sealed

Live driver run: a lying adapter citing a fabricated att- ID
    fails the T3 check with citation_unresolved (dead-letters after
    max attempts); the run seals with the named failure recorded."""
    monkeypatch.chdir(tmp_path)
    wo = tmp_path / "wo.txt"
    wo.write_text(
        "Objective: Citation resolution drill.\n"
        "\n"
        "Development rules:\n"
        "- Preserve existing work.\n"
        "- Reuse the existing stack.\n"
        "- Keep deterministic logic deterministic.\n"
        "- Do not exceed assigned resource limits.\n"
        "\n"
        "Goal 1 [report]: Report the Q3 revenue figure.\n"
        "Done-When: figure reported\n",
        encoding="utf-8")
    rd = tmp_path / "runs"
    args = driver.parse_args([str(wo), "--live", "--run-dir", str(rd),
                              "--max-attempts", "1"])
    adapter = FakeAdapter(
        text_fn=lambda env: "Independently verified revenue: $4.2M. "
                            "See att-deadbeef1234 for the audit report.")
    rc = driver.run_exec(args, "live", wo, wo.read_bytes(), adapter=adapter,
                         dispatch_client=FakeDispatchClient(),
                         sleep_fn=lambda s: None)
    receipt = json.loads((rd / "run-receipt.json").read_text(
        encoding="utf-8"))
    fails = [c for c in receipt.get("checks", [])
             if c.get("op") == "t3-completion" and not c.get("passed")]
    assert fails, "the fabricated citation must fail a T3 check"
    measured = fails[0].get("measured", {})
    assert measured.get("citation_unresolved") == ["att-deadbeef1234"], \
        measured
