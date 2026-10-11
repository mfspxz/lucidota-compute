"""Product-hardening batch 11, cycle 31: import-vs-seal TOCTOU.

- MEDIUM wave14 code-ref binds seal-time bytes, not import-time
  bytes: a swap-restore around the victim's import (neuter a measured
  file, import, restore pristine) left the seal-time tree_sha256
  pristine while the operative code was tampered. driver.py now
  snapshots {rel: sha256} at import (_IMPORT_TIME_DIGESTS);
  _pipeline_code_ref seals import_time_tree_sha256 alongside
  tree_sha256 plus code_ref_drift (changed/added/removed rels;
  non-empty = the violation, sealed as evidence; None = pdir is not
  the import tree, honest unknown). Kind bumped pipeline-tree/3 -> /4.

Zero provider calls: fake adapters only.
"""

import hashlib
from pathlib import Path

import pytest

import driver
from driver import (
    _diff_code_ref_digests,
    _pipeline_code_ref,
    _snapshot_import_time_digests,
)


def _fake_tree(tmp_path):
    cdir = tmp_path / "compute"
    pdir = cdir / "pipeline"
    pdir.mkdir(parents=True)
    (pdir / "a.py").write_text("x = 1\n", encoding="utf-8")
    (pdir / "b.py").write_text("y = 2\n", encoding="utf-8")
    return cdir, pdir


def test_c31_diff_empty_on_identical():
    """CHANGE-DETECTION: pins diff helper"""
    d = {"pipeline/a.py": "aa", "pipeline/b.py": "bb"}
    assert _diff_code_ref_digests(dict(d), dict(d)) == []


def test_c31_diff_changed_added_removed():
    """CHANGE-DETECTION: pins diff wire format"""
    seal = {"pipeline/a.py": "aa2", "pipeline/c.py": "cc"}
    imp = {"pipeline/a.py": "aa", "pipeline/b.py": "bb"}
    assert _diff_code_ref_digests(seal, imp) == [
        "added:pipeline/c.py",
        "changed:pipeline/a.py",
        "removed:pipeline/b.py",
    ]


def test_c31_snapshot_captures_tree(tmp_path):
    """MIXED: snapshot capturing digests is a property; exact sha equality is a pin"""
    _, pdir = _fake_tree(tmp_path)
    snap = _snapshot_import_time_digests(pdir)
    assert snap["pdir"] == str(pdir.resolve())
    assert set(snap["digests"]) == {"pipeline/a.py", "pipeline/b.py"}
    want = hashlib.sha256(b"x = 1\n").hexdigest()
    assert snap["digests"]["pipeline/a.py"] == want


def test_c31_unknown_import_state_on_test_tree(tmp_path):
    # pdir != import tree: import-time fields seal as None (honest
    # unknown), never false-clean.
    """PROPERTY: honest unknown, never false-clean"""
    _, pdir = _fake_tree(tmp_path)
    ref = _pipeline_code_ref(pdir)
    assert ref["kind"] == "pipeline-tree/4"
    assert ref["import_time_tree_sha256"] is None
    assert ref["code_ref_drift"] is None


def test_c31_no_drift_when_unchanged(tmp_path, monkeypatch):
    """PROPERTY: no drift when unchanged"""
    _, pdir = _fake_tree(tmp_path)
    snap = _snapshot_import_time_digests(pdir)
    monkeypatch.setattr(driver, "_IMPORT_TIME_DIGESTS", snap)
    ref = _pipeline_code_ref(pdir)
    assert ref["code_ref_drift"] == []
    assert ref["import_time_tree_sha256"] == ref["tree_sha256"]


def test_c31_drift_flags_changed_file(tmp_path, monkeypatch):
    """PROPERTY: changed file flagged; drift-label is vocabulary"""
    _, pdir = _fake_tree(tmp_path)
    snap = _snapshot_import_time_digests(pdir)
    monkeypatch.setattr(driver, "_IMPORT_TIME_DIGESTS", snap)
    (pdir / "a.py").write_text("x = 999\n", encoding="utf-8")
    ref = _pipeline_code_ref(pdir)
    assert ref["code_ref_drift"] == ["changed:pipeline/a.py"]
    assert ref["import_time_tree_sha256"] != ref["tree_sha256"]


def test_c31_drift_flags_added_removed(tmp_path, monkeypatch):
    """PROPERTY: added and removed files flagged"""
    _, pdir = _fake_tree(tmp_path)
    snap = _snapshot_import_time_digests(pdir)
    monkeypatch.setattr(driver, "_IMPORT_TIME_DIGESTS", snap)
    (pdir / "c.py").write_text("z = 3\n", encoding="utf-8")
    (pdir / "b.py").unlink()
    ref = _pipeline_code_ref(pdir)
    assert ref["code_ref_drift"] == [
        "added:pipeline/c.py",
        "removed:pipeline/b.py",
    ]


def test_c31_live_import_snapshot_covers_tree():
    # The real module-level snapshot exists and covers the measured
    # set (non-empty on the live tree).
    """MIXED: live snapshot covering the tree is a property; digest count is a tree-size pin"""
    snap = driver._IMPORT_TIME_DIGESTS
    assert snap["pdir"] == str(Path(driver.__file__).resolve().parent)
    assert len(snap["digests"]) >= 80
    assert "pipeline/driver.py" in snap["digests"]
    assert "pipeline/confusables.txt" in snap["digests"]
