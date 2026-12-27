#!/usr/bin/env python3
"""collect_build.py — build + test evidence collector (deterministic).

Creates a git worktree at the pinned commit (or HEAD), detects the build
system, runs the test suite with a timeout, records exit status and a
bounded output tail. Cleans up the worktree afterwards.

Usage: collect_build.py <repo_path> <out_json> [timeout_seconds=1200]
Exit 0 always (verdict is in the JSON).
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone

SKIP_BUILD_MARKERS = {"node_modules", "target"}


def run(cmd, cwd, timeout):
    try:
        p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True,
                           errors="replace", timeout=timeout)
        tail = (p.stdout + p.stderr)[-4000:]
        return p.returncode, tail, False
    except subprocess.TimeoutExpired as e:
        out = ""
        if e.stdout:
            out += e.stdout.decode("utf-8", "replace") if isinstance(e.stdout, bytes) else e.stdout
        if e.stderr:
            out += e.stderr.decode("utf-8", "replace") if isinstance(e.stderr, bytes) else e.stderr
        return None, out[-4000:], True


def detect(repo):
    if os.path.exists(os.path.join(repo, "Cargo.toml")):
        # --locked only when a lockfile exists; otherwise --locked refuses
        # to even generate one (false DISPROVEN). --offline always.
        if os.path.exists(os.path.join(repo, "Cargo.lock")):
            return ("cargo", ["cargo", "test", "--locked", "--offline"])
        return ("cargo", ["cargo", "test", "--offline"])
    if os.path.exists(os.path.join(repo, "package.json")):
        return ("npm", ["npm", "test", "--silent"])
    if os.path.exists(os.path.join(repo, "go.mod")):
        return ("go", ["go", "test", "./..."])
    if os.path.exists(os.path.join(repo, "pytest.ini")) or \
       os.path.exists(os.path.join(repo, "pyproject.toml")) or \
       os.path.exists(os.path.join(repo, "setup.py")):
        return ("pytest", [sys.executable, "-m", "pytest", "-q"])
    if os.path.exists(os.path.join(repo, "Makefile")):
        return ("make", ["make", "test"])
    return (None, None)


def main():
    if len(sys.argv) < 3:
        print('usage: collect_build.py <repo_path> <out_json> [timeout]', file=sys.stderr)
        return 2
    repo = os.path.abspath(sys.argv[1])
    out = sys.argv[2]
    timeout = int(sys.argv[3]) if len(sys.argv) > 3 else 1200
    started = datetime.now(timezone.utc).isoformat()
    is_git = os.path.isdir(os.path.join(repo, ".git"))
    head_sha = None
    workdir = repo
    wt = None
    # worktrees + cargo target dirs live on real disk, never /tmp
    # (/tmp is a 512MB tmpfs; a Rust target/ dir fills it mid-build)
    wt_base = os.path.expanduser("~/workspace/dogfood/track-k/worktrees")
    os.makedirs(wt_base, exist_ok=True)
    if is_git:
        pr = subprocess.run(["git", "-C", repo, "rev-parse", "HEAD"],
                            capture_output=True, text=True)
        head_sha = pr.stdout.strip() or None
        wt = tempfile.mkdtemp(prefix="verdict-wt-", dir=wt_base)
        cr = subprocess.run(["git", "-C", repo, "worktree", "add", "--detach",
                             wt, head_sha], capture_output=True, text=True)
        if cr.returncode == 0:
            workdir = wt
    system, cmd = detect(workdir)
    exit_code = None
    timed_out = False
    tool_error = None
    tail = ""
    target_dir = None
    if cmd:
        env = dict(os.environ)
        env["CI"] = "true"
        # keep cargo's target/ on real disk even if TMPDIR points at /tmp
        target_dir = os.path.join(wt_base, "target-" +
                                  os.path.basename(wt or "norepo"))
        env["CARGO_TARGET_DIR"] = target_dir
        try:
            p = subprocess.run(cmd, cwd=workdir, capture_output=True,
                               text=True, errors="replace", timeout=timeout,
                               env=env)
            exit_code = p.returncode
            tail = (p.stdout + p.stderr)[-4000:]
        except subprocess.TimeoutExpired as e:
            timed_out = True
            o = ""
            if e.stdout:
                o += e.stdout.decode("utf-8", "replace") if isinstance(e.stdout, bytes) else e.stdout
            tail = o[-4000:]
        except OSError as e:
            # build tool missing (e.g. cargo not on PATH) — record, don't crash
            tool_error = f"build tool not available: {e}"
    if wt:
        subprocess.run(["git", "-C", repo, "worktree", "remove", "--force", wt],
                       capture_output=True)
        shutil.rmtree(wt, ignore_errors=True)
    # clean the cargo target dir we created on real disk
    if target_dir and target_dir.startswith(wt_base):
        shutil.rmtree(target_dir, ignore_errors=True)

    if tool_error:
        verdict, reason = "UNKNOWN", tool_error
    elif system is None:
        verdict, reason = "UNKNOWN", "no recognized build system"
    elif timed_out:
        verdict, reason = "UNKNOWN", f"test run timed out after {timeout}s"
    elif exit_code == 0:
        verdict, reason = "PROVEN", "build+test exited 0 at pinned commit"
    else:
        verdict, reason = "DISPROVEN", f"build+test exited {exit_code}"

    record = {
        "collector": "build",
        "repo": repo,
        "pinned_sha": head_sha,
        "is_git": is_git,
        "tool": {"name": "collect_build.py", "version": "1.0",
                 "command": f"collect_build.py {repo}",
                 "build_system": system, "test_command": cmd,
                 "timeout_s": timeout},
        "claim": "repository builds and its test suite passes at the pinned commit",
        "verdict": verdict,
        "reason": reason,
        "exit_code": exit_code,
        "timed_out": timed_out,
        "output_tail": tail,
        "started_at": started,
        "finished_at": datetime.now(timezone.utc).isoformat(),
    }
    with open(out, "w") as f:
        json.dump(record, f, indent=1)
    h = hashlib.sha256(open(out, "rb").read()).hexdigest()
    print(json.dumps({"evidence": out, "sha256": h, "verdict": verdict,
                      "system": system, "exit": exit_code}))


if __name__ == "__main__":
    sys.exit(main())
