#!/usr/bin/env python3
"""
Test-gated merge for the compute factory (FACTORY-FIX-001).

The integration bottleneck was: single orchestrator, no pipeline, merges by
vibes. This script is the pipeline. It merges NOTHING unless every gate passes.

Usage:
    python3 merge.py check war-<task>    # run all gates, merge nothing
    python3 merge.py merge  war-<task>   # run gates, then merge --no-ff
    python3 merge.py owners              # print the ownership map

Gates:
    G1 naming      branch matches ^war-[a-z0-9-]+$
    G2 tests       full test suite passes at the branch tip (isolated worktree)
    G3 ownership   branch diff touches only files owned by this task
                   (+ falsification.jsonl, which is append-only for everyone)
    G4 ledger      falsification.jsonl hash chain verifies at the branch tip
                   AND at the trial-merge result (a clean textual merge can
                   still break the chain)
    G5 conflicts   git merge-tree vs main shows zero conflicts
    G6 freshness   branch contains the current main tip (rebase if not)

Any gate failure -> loud refusal on stderr, exit 1, nothing merged.
"""
from __future__ import annotations

import re
import shutil
import subprocess
import sys
import os
import tempfile
from pathlib import Path

CDIR = Path(__file__).resolve().parent
BRANCH_RE = re.compile(r"^war-[a-z0-9-]+$")
# Repo the git commands run against. Defaults to the script's own directory,
# so the integrator can also run a branch's merge.py against the main
# checkout:  COMPUTE_REPO=~/workspace/compute python3 /path/to/merge.py ...
REPO = Path(os.environ.get("COMPUTE_REPO", str(CDIR))).resolve()

# task -> files the task's branch is allowed to modify (relative to compute/)
OWNERSHIP: dict[str, list[str]] = {
    "war-integrity": ["integrity.py", "integrity_tests.py"],
    "war-dispatch": ["dispatch.py", "dispatch_tests.py", "queue.py"],
    "war-registry": ["registry.py", "registry_tests.py"],
    "war-router": ["router.py", "governor.py", "governor_tests.py",
                   "budget.py", "warroom.py"],
    "war-mediums": ["adapters/nvidia.py", "adapters/ai_router.py",
                    "adapters/subprocess_adapter.py",
                    "mediums_tests.py", "strategies_tests.py",
                    "boundary_tests_gen.py"],
    "war-errors": ["errors.py", "errors_tests.py"],
    "war-recovery": ["recovery.py", "recovery_tests.py"],
    "war-threat": ["THREAT-MODEL.md", "threat_tests.py"],
    "war-bench": ["bench_router.py", "bench_results.json"],
    "war-merge": ["merge.py", "MERGE-PROTOCOL.md", ".gitignore"],
    "war-probe": ["probe_target.py", "probe_c.py", "probe_d.py"],
    "war-conflict-a": ["probe_a.py"],
    "war-conflict-b": ["probe_b.py"],
    "war-clean-a": ["probe_c.py"],
    "war-clean-b": ["probe_d.py"],
}
# Append-only for every war-* branch. Tampering is caught by G4 (chain verify),
# which is stronger than an ownership rule here.
APPEND_SHARED = ["falsification.jsonl"]

REFUSALS: list[str] = []


def run(*args: str, cwd: Path | None = None,
        check: bool = False) -> subprocess.CompletedProcess:
    return subprocess.run(args, cwd=str(cwd or REPO), capture_output=True,
                          text=True, check=check)


def refuse(gate: str, reason: str, fix: str) -> None:
    msg = (f"\nMERGE REFUSED [{gate}]\n"
           f"  reason: {reason}\n"
           f"  fix:    {fix}\n")
    REFUSALS.append(msg)
    print(msg, file=sys.stderr)


def gate_naming(branch: str) -> bool:
    if not BRANCH_RE.match(branch):
        refuse("G1 naming",
               f"branch '{branch}' does not match ^war-[a-z0-9-]+$",
               "rename the branch: git branch -m war-<task>")
        return False
    r = run("git", "rev-parse", "--verify", branch)
    if r.returncode != 0:
        refuse("G1 naming", f"branch '{branch}' does not exist",
               "check the branch name / push state")
        return False
    if branch not in OWNERSHIP:
        refuse("G1 naming",
               f"task '{branch}' is not registered in merge.py OWNERSHIP",
               "register the task and its file set in OWNERSHIP first")
        return False
    return True


def gate_tests(branch: str) -> bool:
    """Full test suite at the branch tip, in a disposable worktree."""
    workdir = Path(tempfile.mkdtemp(prefix="merge-check-"))
    try:
        r = run("git", "worktree", "add", "--detach", str(workdir), branch)
        if r.returncode != 0:
            refuse("G2 tests", f"cannot create worktree: {r.stderr.strip()}",
                   "check git worktree state")
            return False
        suites = sorted(p.name for p in workdir.glob("*_tests.py"))
        if not suites:
            refuse("G2 tests", "no *_tests.py suites found at branch tip",
                   "a branch with no tests cannot be merged")
            return False
        failed: list[str] = []
        for suite in suites:
            t = run(sys.executable, suite, cwd=workdir)
            if t.returncode != 0:
                tail = (t.stdout + t.stderr).strip().splitlines()[-5:]
                failed.append(f"{suite} -> " + " | ".join(tail))
        if failed:
            refuse("G2 tests",
                   f"{len(failed)}/{len(suites)} suites failed at {branch}:\n    "
                   + "\n    ".join(failed),
                   "fix the failures on the branch, then re-run check")
            return False
        print(f"  G2 tests: {len(suites)}/{len(suites)} suites pass at {branch}")
        return True
    finally:
        run("git", "worktree", "remove", "--force", str(workdir))
        shutil.rmtree(workdir, ignore_errors=True)


def _changed_files(branch: str) -> list[str]:
    r = run("git", "diff", "--name-only", f"main...{branch}", check=True)
    return [f for f in r.stdout.split() if f]


def gate_ownership(branch: str) -> bool:
    allowed = set(OWNERSHIP[branch]) | set(APPEND_SHARED)
    changed = _changed_files(branch)
    bad = [f for f in changed if f not in allowed]
    if bad:
        refuse("G3 ownership",
               f"branch '{branch}' touches files outside its ownership: {bad}",
               "register ownership in OWNERSHIP, or move the change to the "
               "owning task's branch")
        return False
    if not changed:
        refuse("G3 ownership", f"branch '{branch}' changes nothing",
               "empty branches are not merged")
        return False
    print(f"  G3 ownership: {len(changed)} changed file(s) all owned by {branch}")
    return True


def gate_ledger(branch: str) -> bool:
    workdir = Path(tempfile.mkdtemp(prefix="merge-ledger-"))
    try:
        run("git", "worktree", "add", "--detach", str(workdir), branch,
            check=True)
        code = (
            "import sys; sys.path.insert(0, '.');"
            "import integrity;"
            "ok, detail = integrity.verify_chain('falsification.jsonl');"
            "print('CHAIN_OK' if ok else f'CHAIN_BAD {detail}')"
        )
        r = run(sys.executable, "-c", code, cwd=workdir)
        if "CHAIN_OK" not in r.stdout:
            refuse("G4 ledger",
                   f"falsification chain does not verify at {branch}: "
                   f"{(r.stdout + r.stderr).strip()[-200:]}",
                   "repair the chain (integrity.append_chained) — do not "
                   "rewrite history")
            return False
        print("  G4 ledger: falsification chain verifies")
        return True
    finally:
        run("git", "worktree", "remove", "--force", str(workdir))
        shutil.rmtree(workdir, ignore_errors=True)


def gate_conflicts(branch: str) -> bool:
    """G5: trial-merge the branch into main in a disposable worktree using
    the REAL merge machinery. Refuse on any conflict.

    G4b: after a textually clean merge, re-verify the falsification hash
    chain at the MERGE RESULT. A clean textual merge can still break the
    chain (e.g. branch tampers an early record while main appends at the
    tip) — verifying only the branch tip would miss it.

    (Do NOT use `git read-tree` 3-way into a temp index here: it can
    silently resolve to one side's blob with no unmerged entries, dropping
    the other side's ledger append without a trace.)
    """
    workdir = Path(tempfile.mkdtemp(prefix="merge-trial-"))
    try:
        r = run("git", "worktree", "add", "--detach", str(workdir), "main")
        if r.returncode != 0:
            refuse("G5 conflicts",
                   f"cannot create trial worktree: {r.stderr.strip()}",
                   "check git worktree state")
            return False
        m = run("git", "merge", "--no-commit", "--no-ff", branch,
                cwd=workdir)
        u = run("git", "ls-files", "--unmerged", cwd=workdir)
        if m.returncode != 0 or u.stdout.strip():
            files = sorted({l.split("\t")[-1]
                            for l in u.stdout.splitlines()}) or ["(unknown)"]
            refuse("G5 conflicts",
                   f"branch '{branch}' conflicts with main in: {files}",
                   "rebase the branch onto main and resolve conflicts, then "
                   "re-run check")
            return False
        print("  G5 conflicts: none vs main")
        # G4b: chain must survive the merge itself.
        code = (
            "import sys; sys.path.insert(0, '.');"
            "import integrity;"
            "ok, detail = integrity.verify_chain('falsification.jsonl');"
            "print('CHAIN_OK' if ok else f'CHAIN_BAD {detail}')"
        )
        c = run(sys.executable, "-c", code, cwd=workdir)
        if "CHAIN_OK" not in c.stdout:
            refuse("G4b ledger(post-merge)",
                   "falsification chain verifies at the branch tip but BREAKS "
                   f"at the merge result: {(c.stdout + c.stderr).strip()[-200:]}",
                   "rebase and re-append records so the chain is linear; "
                   "never rewrite history")
            return False
        print("  G4b ledger: chain verifies at merge result")
        return True
    finally:
        run("git", "merge", "--abort", cwd=workdir)
        run("git", "worktree", "remove", "--force", str(workdir))
        shutil.rmtree(workdir, ignore_errors=True)


def gate_freshness(branch: str) -> bool:
    r = run("git", "merge-base", "--is-ancestor", "main", branch)
    if r.returncode != 0:
        refuse("G6 freshness",
               f"branch '{branch}' does not contain the current main tip",
               "git rebase main, re-run the test gate, then merge")
        return False
    print("  G6 freshness: branch contains main tip")
    return True


def check(branch: str) -> bool:
    print(f"merge gates for {branch}:")
    ok = gate_naming(branch)
    ok = gate_tests(branch) and ok
    ok = gate_ownership(branch) and ok
    ok = gate_ledger(branch) and ok
    ok = gate_conflicts(branch) and ok
    ok = gate_freshness(branch) and ok
    # Run cheap gates even if an early one failed, so the builder gets the
    # full refusal list in one pass. (G2/G4 use worktrees; order kept cheap-last
    # is not critical here.)
    return ok


def do_merge(branch: str) -> int:
    cur = run("git", "rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
    if cur != "main":
        refuse("precondition", f"not on main (on {cur})",
               "git checkout main with a clean tree, then merge")
        return 1
    if run("git", "status", "--porcelain").stdout.strip():
        refuse("precondition", "working tree is dirty",
               "commit or stash, then merge")
        return 1
    if not check(branch):
        print(f"\n{branch}: NOT MERGED", file=sys.stderr)
        return 1
    r = run("git", "merge", "--no-ff", branch,
            "-m", f"merge: {branch} (gates G1-G6 green)")
    if r.returncode != 0:
        refuse("merge", f"git merge failed: {r.stderr.strip()[:200]}",
               "resolve manually; the gates passed so this is unexpected")
        return 1
    run("git", "branch", "-d", branch)
    print(f"\n{branch}: MERGED into main "
          f"({run('git', 'rev-parse', '--short', 'HEAD').stdout.strip()})")
    return 0


def main(argv: list[str]) -> int:
    if len(argv) < 2 or argv[0] not in ("check", "merge", "owners"):
        print(__doc__.strip().split("\n\n")[2])
        return 2
    if argv[0] == "owners":
        for task, files in OWNERSHIP.items():
            print(f"{task}: {', '.join(files)}")
        print(f"(append-shared): {', '.join(APPEND_SHARED)}")
        return 0
    branch = argv[1]
    if argv[0] == "check":
        return 0 if check(branch) else 1
    return do_merge(branch)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
