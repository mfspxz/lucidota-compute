# ph_cycle27_test.py -- cycle 27: skip-worktree defeats git_dirty (LOW wave12).
#
# The cycle-21 fix checked `git ls-files -v` tags with islower(), which
# catches --assume-unchanged (lowercase 'h') but NOT --skip-worktree
# (uppercase 'S'). The check is now "any tag other than 'H'": 'H' is the
# only tag for cached-and-unmodified. These tests build scratch git
# repos and call the real driver._pipeline_code_ref against them.
#
# Pure ASCII; no git state of the real repo is touched.

import os
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(__file__))

import driver  # noqa: E402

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


def _ref(pdir):
    return driver._pipeline_code_ref(pdir=pdir)


def test_skip_worktree_modified_file_is_dirty():
    """PROPERTY: suppression-resistant dirty detection"""
    repo, pdir = _scratch_repo()
    xp = os.path.join(pdir, "x.py")
    with open(xp, "w") as f:
        f.write("X = 2\n")
    _git(repo, "update-index", "--skip-worktree", "pipeline/x.py")
    ref = _ref(pdir)
    assert ref.get("git_dirty") is True, ref


def test_assume_unchanged_still_detected():
    """PROPERTY: suppression-resistant dirty detection"""
    repo, pdir = _scratch_repo()
    xp = os.path.join(pdir, "x.py")
    with open(xp, "w") as f:
        f.write("X = 2\n")
    _git(repo, "update-index", "--assume-unchanged", "pipeline/x.py")
    ref = _ref(pdir)
    assert ref.get("git_dirty") is True, ref


def test_plain_modification_is_dirty():
    """CHANGE-DETECTION: control pin"""
    repo, pdir = _scratch_repo()
    xp = os.path.join(pdir, "x.py")
    with open(xp, "w") as f:
        f.write("X = 2\n")
    ref = _ref(pdir)
    assert ref.get("git_dirty") is True, ref


def test_clean_tree_is_not_dirty():
    """CHANGE-DETECTION: control pin"""
    repo, pdir = _scratch_repo()
    ref = _ref(pdir)
    assert ref.get("git_dirty") is False, ref
    # tree hash still covers the file bytes
    assert ref["kind"] == "pipeline-tree/4"
    assert ref["files"] >= 1
