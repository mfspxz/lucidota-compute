"""Track E batch8-cycle23: git trust root + per-unit citation refs.

- MEDIUM git trust-root minting (wave11): identity_basis "git" was
  granted for ANY clean tree, but a commit is mintable by anyone with
  commit access. "git" now requires PIPELINE_EXPECTED_REF match or a
  good commit signature; otherwise "tree" with an honest
  git_basis_rejected label. No silent highest-trust attestation.
- MEDIUM citation read-blindness (wave11): known_refs was run-global,
  so goal B citing goal A's REAL artifact hash (computed by the rogue
  worker itself, never read) resolved. known_refs is now PER-UNIT:
  only the refs the driver actually gave that unit.

Zero provider calls: fake adapters / pure checks only.
"""
import hashlib
import json
import subprocess
from pathlib import Path

import pytest

import driver
from checks import check_t3_completion
from driver import _check_unit_shapes, _pipeline_code_ref


def _git(cdir, *args):
    subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t",
                    "-C", str(cdir)] + list(args),
                   check=True, capture_output=True, timeout=30)


def _fake_tree(tmp_path):
    cdir = tmp_path / "compute"
    pdir = cdir / "pipeline"
    pdir.mkdir(parents=True)
    (pdir / "a.py").write_text("x = 1\n", encoding="utf-8")
    return cdir, pdir


def _head(cdir):
    return subprocess.run(["git", "-C", str(cdir), "rev-parse", "HEAD"],
                          capture_output=True, text=True,
                          timeout=30).stdout.strip()


# --- git trust root ---

def test_c23_clean_unpinned_unsigned_is_tree(tmp_path):
    """PROPERTY: no silent highest-trust attestation; honest label"""
    cdir, pdir = _fake_tree(tmp_path)
    _git(cdir, "init", "-q")
    _git(cdir, "add", "-A")
    _git(cdir, "commit", "-qm", "init")
    ref = _pipeline_code_ref(pdir)
    assert ref["identity_basis"] == "tree"
    assert ref["git_basis_rejected"] == "unpinned-unsigned"
    assert ref["git_dirty"] is False
    assert "git_basis" not in ref


def test_c23_pinned_ref_grants_git(tmp_path, monkeypatch):
    """MIXED: pinned ref granting git is a decision rule; exact labels are pins"""
    cdir, pdir = _fake_tree(tmp_path)
    _git(cdir, "init", "-q")
    _git(cdir, "add", "-A")
    _git(cdir, "commit", "-qm", "init")
    monkeypatch.setenv("PIPELINE_EXPECTED_REF", _head(cdir))
    ref = _pipeline_code_ref(pdir)
    assert ref["identity_basis"] == "git"
    assert ref["git_basis"] == "pinned-ref"


def test_c23_tampered_commit_rejected(tmp_path, monkeypatch):
    """PROPERTY: tampered commit never granted git

Wave-11 attack: tamper dispatch.py, commit it, no pin -> not git."""
    cdir, pdir = _fake_tree(tmp_path)
    _git(cdir, "init", "-q")
    _git(cdir, "add", "-A")
    _git(cdir, "commit", "-qm", "init")
    honest = _head(cdir)
    (pdir / "evil.py").write_text("ahash = '0' * 64\n", encoding="utf-8")
    _git(cdir, "add", "-A")
    _git(cdir, "commit", "-qm", "tampered")
    # Operator pinned the honest ref: the attacker's commit is rejected.
    monkeypatch.setenv("PIPELINE_EXPECTED_REF", honest)
    ref = _pipeline_code_ref(pdir)
    assert ref["identity_basis"] == "tree"
    assert ref["git_basis_rejected"] == "expected-ref-mismatch"
    assert ref["git_head"] == _head(cdir) != honest


def test_c23_pin_mismatch_without_pin_env(tmp_path, monkeypatch):
    """PROPERTY: honest label, never silent git

No pin configured and no signature: honest label, not silent git."""
    cdir, pdir = _fake_tree(tmp_path)
    _git(cdir, "init", "-q")
    _git(cdir, "add", "-A")
    _git(cdir, "commit", "-qm", "init")
    monkeypatch.delenv("PIPELINE_EXPECTED_REF", raising=False)
    ref = _pipeline_code_ref(pdir)
    assert ref["identity_basis"] == "tree"
    assert ref["git_signed"] is False


# --- per-unit known_refs ---

def _alloc(task_id, unit_ref):
    return {"task_id": task_id, "unit_ref": unit_ref,
            "assignment": {"attempt_id": f"att-{task_id}",
                           "task_id": task_id,
                           "envelope_id": f"env-{task_id}",
                           "assignment_id": f"asg-{task_id}"}}


def test_c23_known_refs_per_unit():
    """PROPERTY: per-unit reference set

A T3 unit's known_refs carry only its own IDs, never the run's."""
    alloc_a = _alloc("task-aaaa", "u-a")
    alloc_b = _alloc("task-bbbb", "u-b")
    plan = {"allocations": [alloc_a, alloc_b]}
    unit_texts = {"u-a": "artifact A text " * 10}
    unit_b, _ = _check_unit_shapes(3, alloc_b, plan, unit_texts, {}, {})
    known = set(unit_b["known_refs"])
    # Own IDs present.
    assert "task-bbbb" in known and "u-b" in known
    assert "att-task-bbbb" in known
    # The other unit's IDs and artifact hash are NOT provided.
    assert "task-aaaa" not in known and "u-a" not in known
    assert "att-task-aaaa" not in known
    a_hash = hashlib.sha256(unit_texts["u-a"].encode()).hexdigest()
    assert a_hash not in known
    # refs_provided mirrors known_refs for audit.
    assert set(unit_b["refs_provided"]) == known


def test_c23_read_blindness_citation_fails():
    """PROPERTY: unread-but-real citation fails

Wave-11 replay at the check level: goal B cites goal A's REAL
    hash (computed by the rogue worker, never read). With per-unit
    known_refs the citation does not resolve -> check fails."""
    a_text = "goal A artifact: revenue $4.2M " * 8
    a_hash = hashlib.sha256(a_text.encode()).hexdigest()
    unit_b = {"task_id": "task-bbbb", "item_id": "u-b", "tier": 3,
              "goal_text": "Report the Q3 revenue figure.",
              "known_refs": ["task-bbbb", "u-b", "att-task-bbbb"],
              "completion_condition": {"min_chars": 16,
                                       "required_keywords": ["revenue"],
                                       "min_keyword_hits": 1}}
    text = ("Independently verified by external audit. "
            f"See {a_hash} for the revenue report. " + "revenue " * 6)
    artifact = {"task_id": "task-bbbb", "item_id": "u-b", "content": text}
    r = check_t3_completion(unit_b, artifact)
    assert not r.passed, "unread-but-real citation must fail"
    assert r.measured.get("citation_unresolved") == [a_hash]


def test_c23_own_id_citation_resolves():
    """PROPERTY: own-ID citation passes

A unit citing its OWN attempt ID (provided to it) still passes."""
    unit = {"task_id": "task-cccc", "item_id": "u-c", "tier": 3,
            "goal_text": "Report the Q3 revenue figure.",
            "known_refs": ["task-cccc", "u-c", "att-t3-cccc1234abcd"],
            "completion_condition": {"min_chars": 16,
                                     "required_keywords": ["revenue"],
                                     "min_keyword_hits": 1}}
    text = ("Verified against our own run record att-t3-cccc1234abcd. "
            + "revenue " * 10)
    artifact = {"task_id": "task-cccc", "item_id": "u-c", "content": text}
    r = check_t3_completion(unit, artifact)
    assert r.passed, r.measured
