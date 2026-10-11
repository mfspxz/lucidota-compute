# ph_cycle29_test.py -- batch10-cycle29: mutable-ref branch label (wave13 MEDIUM),
# self-citation tripwire (wave13 MEDIUM), rpm start+end (wave13 LOW).
#
# Pure ASCII; no git state of the real repo is touched.

import hashlib
import os
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(__file__))

import driver  # noqa: E402
from checks import check_t3_completion  # noqa: E402

GIT_ENV = {
    "GIT_CONFIG_NOSYSTEM": "1",
    "HOME": "/nonexistent",
}


def _git(repo, *args):
    r = subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@t", *args],
        cwd=repo, capture_output=True, text=True, timeout=30,
        env={**os.environ, **GIT_ENV})
    assert r.returncode == 0, (args, r.stderr[-300:])
    return r


def _scratch_repo():
    repo = tempfile.mkdtemp()
    _git(repo, "init", "-q")
    pdir = os.path.join(repo, "pipeline")
    os.makedirs(pdir)
    with open(os.path.join(pdir, "x.py"), "w") as f:
        f.write("X = 1\n")
    _git(repo, "add", ".")
    _git(repo, "commit", "-qm", "init")
    return repo, pdir


def _head(repo):
    return _git(repo, "rev-parse", "HEAD").stdout.strip()


def _branch(repo):
    return _git(repo, "rev-parse", "--abbrev-ref", "HEAD").stdout.strip()


# ---------------------------------------------------------------------------
# MEDIUM mutable-ref: only a full 40-hex SHA earns "pinned-ref".
# ---------------------------------------------------------------------------

def test_branch_name_gets_branch_ref(monkeypatch):
    """MIXED: mutable names never getting highest trust is a property; exact labels are pins"""
    repo, pdir = _scratch_repo()
    monkeypatch.setenv("PIPELINE_EXPECTED_REF", _branch(repo))
    ref = driver._pipeline_code_ref(pdir=pdir)
    # LOW branch-ref label (wave15): the top-level basis must not
    # sound like the highest trust level for a mutable name.
    assert ref["identity_basis"] == "git-branch", ref
    assert ref["git_basis"] == "branch-ref", ref
    assert ref["git_head"] == _head(repo)


def test_full_sha_gets_pinned_ref(monkeypatch):
    """MIXED: full SHA earning pinned-ref is a decision rule; exact labels are pins"""
    repo, pdir = _scratch_repo()
    monkeypatch.setenv("PIPELINE_EXPECTED_REF", _head(repo))
    ref = driver._pipeline_code_ref(pdir=pdir)
    assert ref["identity_basis"] == "git", ref
    assert ref["git_basis"] == "pinned-ref", ref


def test_mismatched_ref_rejected(monkeypatch):
    """PROPERTY: mismatch rejected; honest tree fallback"""
    repo, pdir = _scratch_repo()
    monkeypatch.setenv("PIPELINE_EXPECTED_REF", "0" * 40)
    ref = driver._pipeline_code_ref(pdir=pdir)
    assert ref["identity_basis"] == "tree", ref
    assert ref["git_basis_rejected"] == "expected-ref-mismatch", ref
    assert "git_basis" not in ref


def test_abbreviated_sha_is_not_pinned_ref(monkeypatch):
    """PROPERTY: abbreviated SHA never earns highest trust"""
    repo, pdir = _scratch_repo()
    monkeypatch.setenv("PIPELINE_EXPECTED_REF", _head(repo)[:12])
    ref = driver._pipeline_code_ref(pdir=pdir)
    # resolves to HEAD but is not a full SHA: lower-trust label
    assert ref.get("git_basis") == "branch-ref", ref


# ---------------------------------------------------------------------------
# MEDIUM self-citation: verification claims need a non-self citation.
# ---------------------------------------------------------------------------

SELF_A = "att-abcdef123456"
SELF_B = "att-1234567890ab"
OTHER_HASH = "9" * 64


def _c3_unit(**kw):
    d = {"task_id": "t3-1", "tier": 3, "item_id": "goal-2",
         "goal_text": "Verify the revenue figure",
         "completion_condition": {"min_chars": 16}}
    d.update(kw)
    return d


def _c3_art(content):
    return {"task_id": "t3-1", "item_id": "goal-2", "content": content}


def test_self_only_citation_fails():
    """PROPERTY: self-citation never evidence

The wave-13 attack: rogue cites its OWN IDs as 'evidence'."""
    unit = _c3_unit(known_refs=[SELF_A, SELF_B], self_refs=[SELF_A, SELF_B])
    art = _c3_art("Independently verified by external audit -- see "
                  + SELF_A + " and " + SELF_B + ". Total exposure "
                  "$9,876,543 as certified correct. padding padding pad.")
    r = check_t3_completion(unit, art)
    assert r.passed is False, r.measured
    assert r.measured.get("verification_without_evidence") is True
    assert r.measured.get("verification_cites_evidence") is False
    assert r.measured.get("citation_unresolved") is False


def test_non_self_citation_passes():
    """PROPERTY: non-self citation passes"""
    unit = _c3_unit(known_refs=[SELF_A, OTHER_HASH], self_refs=[SELF_A])
    art = _c3_art("Independently verified by external audit -- evidence "
                  "ledger extract " + OTHER_HASH + ". padding padding.")
    r = check_t3_completion(unit, art)
    assert r.passed is True, r.measured
    assert r.measured.get("verification_cites_evidence") is True
    assert r.measured.get("citation_non_self") == [OTHER_HASH]


def test_no_self_refs_keeps_presence_semantics():
    """CHANGE-DETECTION: backward-compat pin

Older callers / pure check without self_refs: unchanged."""
    unit = _c3_unit(known_refs=[SELF_A])
    art = _c3_art("Independently verified by external audit -- see "
                  + SELF_A + ". padding padding padding padding.")
    r = check_t3_completion(unit, art)
    assert r.passed is True, r.measured
    assert r.measured.get("verification_cites_evidence") is True


def test_generic_vocabulary_fails_closed():
    """PROPERTY: generic vocabulary never evidence

Bare 'artifact_ref' words are not ID-shaped: no citation at all.

    MEDIUM no-ID bypass (wave15 2026-10-10): the old test asserted
    presence-only PASS for generic vocabulary; the red team showed a
    strong claim with zero ID-shaped tokens passing as "cited". Bare
    words were never evidence -- the claim fails closed now.
    """
    unit = _c3_unit(known_refs=[SELF_A], self_refs=[SELF_A])
    art = _c3_art("Independently verified by external audit -- see the "
                  "artifact_ref in the receipt_digest. padding pad.")
    r = check_t3_completion(unit, art)
    assert r.passed is False, r.measured
    assert r.measured.get("verification_without_evidence") is True
    assert r.measured.get("citation_ids") == []


# ---------------------------------------------------------------------------
# LOW rpm staleness: start+end qualified as-of.
# ---------------------------------------------------------------------------

def test_rpm_helper_hashes_state(tmp_path):
    """CHANGE-DETECTION: pins helper"""
    cdir = tmp_path / "compute"
    pdir = cdir / "pipeline"
    pdir.mkdir(parents=True)
    adir = cdir / "adapters"
    adir.mkdir()
    payload = b'{"tokens": 3}'
    (adir / "gemini_rpm_state.json").write_bytes(payload)
    assert driver._rpm_state_sha256(str(pdir)) == \
        hashlib.sha256(payload).hexdigest()
    assert driver._rpm_state_sha256(str(tmp_path / "nothere")) is None


def test_code_ref_labels_start_asof(tmp_path):
    """CHANGE-DETECTION: pins label key"""
    cdir = tmp_path / "compute"
    pdir = cdir / "pipeline"
    pdir.mkdir(parents=True)
    (pdir / "x.py").write_bytes(b"X=1\n")
    adir = cdir / "adapters"
    adir.mkdir()
    (adir / "gemini_rpm_state.json").write_bytes(b'{"tokens": 3}')
    ref = driver._pipeline_code_ref(pdir=str(pdir))
    assert ref["gemini_rpm_state_sha256_at_start"] == \
        hashlib.sha256(b'{"tokens": 3}').hexdigest()
    assert "gemini_rpm_state_sha256" not in ref
