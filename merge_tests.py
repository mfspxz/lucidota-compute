#!/usr/bin/env python3
"""Row 230 tests: merge CAS + dry-run default + donor kept, fixture repo."""
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import merge


def git(repo, *args):
    r = subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True)
    assert r.returncode == 0, f"git {args}: {r.stderr}"
    return r.stdout.strip()


def fixture() -> Path:
    repo = Path(tempfile.mkdtemp(prefix="merge-fixture-"))
    git(repo, "init", "-b", "main")
    git(repo, "config", "user.email", "t@t")
    git(repo, "config", "user.name", "t")
    (repo / "integrity.py").write_text(
        "def verify_chain(p):\n    return True, 'ok'\n")
    (repo / "falsification.jsonl").write_text("{}\n")
    (repo / "probe_c.py").write_text("X = 1\n")
    (repo / "probe_tests.py").write_text("print('ok')\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-m", "base")
    git(repo, "checkout", "-b", "war-clean-a")  # owns probe_c.py
    (repo / "probe_c.py").write_text("X = 2\n")
    git(repo, "commit", "-am", "work")
    git(repo, "checkout", "main")
    merge.REPO = repo
    merge.REFUSALS.clear()
    return repo


def test_dry_run_mutates_nothing():
    repo = fixture()
    before = git(repo, "rev-parse", "main")
    assert merge.do_merge("war-clean-a") == 0  # dry-run is the default
    assert git(repo, "rev-parse", "main") == before
    assert git(repo, "rev-parse", "--verify", "war-clean-a")


def test_execute_merges_and_keeps_donor():
    repo = fixture()
    assert merge.do_merge("war-clean-a", execute=True) == 0
    assert (repo / "probe_c.py").read_text() == "X = 2\n"
    # donor branch intact by default
    assert git(repo, "rev-parse", "--verify", "war-clean-a")


def test_cas_target_advancing_refuses():
    repo = fixture()
    real = merge.check_pinned

    def advancing(branch):
        ok, pinned = real(branch)
        # target advances after gates, before merge: receipt must die
        (repo / "probe_tests.py").write_text("print('moved')\n")
        git(repo, "commit", "-am", "advance main")
        return ok, pinned

    merge.check_pinned = advancing
    try:
        before = git(repo, "rev-parse", "main")
        assert merge.do_merge("war-clean-a", execute=True) == 1
    finally:
        merge.check_pinned = real
    # only the advancing commit landed; no merge commit
    assert git(repo, "rev-list", "--count", f"{before}..main") == "1"
    assert any("CAS" in r for r in merge.REFUSALS)


def test_unowned_file_refuses():
    repo = fixture()
    git(repo, "checkout", "war-clean-a")
    (repo / "integrity.py").write_text("# tampered\n")
    git(repo, "commit", "-am", "unowned")
    git(repo, "checkout", "main")
    assert merge.do_merge("war-clean-a", execute=True) == 1
    assert (repo / "probe_c.py").read_text() == "X = 1\n"


if __name__ == "__main__":
    test_dry_run_mutates_nothing()
    test_execute_merges_and_keeps_donor()
    test_cas_target_advancing_refuses()
    test_unowned_file_refuses()
    print("merge_tests: 4/4 pass")
