# Cycle 21: FAIRNESS_LIMIT rotation (LOW wave10) + git_dirty
# suppressible (LOW wave10) + DRIVER.md honest boundaries.
#
# The per-(pool, task_id) *rate* cap killed the cheap single-identity
# loop, but rotating task_ids still exhausts the pool in 120s TTL
# windows -- the allocator's protocol has no per-claimant identity,
# so that residual is documented, not pretended away. What IS
# enforceable: a single task_id never needs concurrent active holds
# (sequential dispatch; retries dedupe). Those are now capped.
#
# git_dirty was suppressible via `git update-index --assume-unchanged`
# (porcelain reports clean). `git ls-files -v` lowercase tags now
# count as dirty too.

import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import allocate
import driver
from allocate import QuotaCoordinator, UNMEASURED


class Clock:
    def __init__(self):
        self.t = datetime(2026, 1, 1, tzinfo=timezone.utc)

    def now(self):
        return self.t

    def advance(self, seconds):
        from datetime import timedelta
        self.t = self.t + timedelta(seconds=seconds)


def _coord(tmp_path, clock, limit=100):
    c = QuotaCoordinator(log_path=str(tmp_path / "r.jsonl"),
                         now_fn=clock.now)
    pid = "pool-fair-21"
    c.pools = {pid: {
        "schema": "lucidota-sched/1#quota-pool", "pool_id": pid,
        "profile_id": "test", "window_kind": "rate-1m", "limit": limit,
        "limit_provenance": "measured", "held": 0, "consumed": 0,
        "tpm_in_limit": UNMEASURED, "tpm_out_limit": UNMEASURED,
        "concurrency_limit": UNMEASURED}}
    return c, pid


def _req(task, n=1):
    return {"task_id": task, "attempt_id": "a%d" % n, "units": 1,
            "minter": "pipeline-driver"}


def test_fair_concurrent_cap(tmp_path):
    """PROPERTY: per-task concurrent active holds capped"""
    c, pid = _coord(tmp_path, Clock())
    ids = []
    for i in range(allocate.FAIR_MAX_ACTIVE_PER_TASK):
        r = c.reserve(pid, _req("t-stack", i))
        assert not r.get("refused"), r
        ids.append(r["reservation_id"])
    fifth = c.reserve(pid, _req("t-stack", 99))
    assert fifth.get("refused")
    assert fifth["reason_code"] == "FAIRNESS_LIMIT"


def test_fair_concurrent_legit(tmp_path):
    """PROPERTY: normal hold and release never trips the cap"""
    c, pid = _coord(tmp_path, Clock())
    r1 = c.reserve(pid, _req("t-legit", 1))
    assert not r1.get("refused")
    assert c.release(r1["reservation_id"]) is True
    r2 = c.reserve(pid, _req("t-legit", 2))
    assert not r2.get("refused"), "normal hold/release must not trip"


def test_fair_concurrent_expired(tmp_path):
    """PROPERTY: expired holds never count"""
    clock = Clock()
    c, pid = _coord(tmp_path, clock)
    for i in range(allocate.FAIR_MAX_ACTIVE_PER_TASK):
        r = c.reserve(pid, _req("t-old", i))
        assert not r.get("refused")
    clock.advance(allocate.RESERVATION_TTL_S + 1)
    r = c.reserve(pid, _req("t-old", 99))
    assert not r.get("refused"), "expired holds must not count"


def _git_repo(tmp_path):
    root = tmp_path / "repo"
    (root / "pipeline").mkdir(parents=True)
    (root / "pipeline" / "a.py").write_text("x = 1\n", encoding="utf-8")
    env = {"GIT_CONFIG_NOSYSTEM": "1", "HOME": str(tmp_path)}
    def git(*a):
        subprocess.run(["git", "-c", "user.email=t@t", "-c",
                        "user.name=t", *a], cwd=root, check=True,
                       capture_output=True, env={**dict(__import__("os").environ), **env})
    git("init", "-q")
    git("add", "pipeline/a.py")
    git("commit", "-qm", "init")
    return root


def _ref(pdir):
    return driver._pipeline_code_ref(pdir=pdir)


def test_git_dirty_clean(tmp_path):
    """CHANGE-DETECTION: control pin"""
    ref = _ref(_git_repo(tmp_path) / "pipeline")
    assert ref["git_dirty"] is False


def test_git_dirty_modified(tmp_path):
    """CHANGE-DETECTION: detection pin"""
    root = _git_repo(tmp_path)
    (root / "pipeline" / "a.py").write_text("x = 2\n", encoding="utf-8")
    assert _ref(root / "pipeline")["git_dirty"] is True


def test_git_dirty_assume_unchanged(tmp_path):
    """PROPERTY: suppression-resistant dirty detection"""
    import os
    root = _git_repo(tmp_path)
    (root / "pipeline" / "a.py").write_text("x = 2\n", encoding="utf-8")
    env = {"GIT_CONFIG_NOSYSTEM": "1", "HOME": str(tmp_path)}
    subprocess.run(["git", "update-index", "--assume-unchanged",
                    "pipeline/a.py"], cwd=root, check=True,
                   capture_output=True,
                   env={**dict(os.environ), **env})
    # porcelain alone reports clean; the ls-files -v tag catches it.
    ref = _ref(root / "pipeline")
    assert ref["git_dirty"] is True, \
        "assume-unchanged suppression must count as dirty"
