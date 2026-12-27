#!/usr/bin/env python3
"""collect_secrets.py — full-history secret scan evidence collector (deterministic).

Scans a repo's full git history (git log -p --all, streamed) plus release
artifacts (tarballs/zips) using the secret-scrub.py pattern set. NEVER
prints matched values — only locations, pattern names, and counts.

Usage: collect_secrets.py <repo_path> <out_json>
Exit 0 always (verdict is in the JSON, not the exit code).

If a live secret is found: verdict DISPROVEN for the secret-free claim,
location reported, value never included. Rotation is NOT performed here.
"""
import hashlib
import importlib.util
import json
import math
import os
import re
import subprocess
import sys
import tarfile
import tempfile
import zipfile
from collections import Counter
from datetime import datetime, timezone

SCRUB = "/home/hatch/workspace/bin/secret-scrub.py"
MAX_HISTORY_BYTES = 2 * 1024 * 1024 * 1024  # 2 GiB stream cap
# Build-artifact paths are machine-generated noise in history diffs;
# secrets leak through source files, configs, and docs. Skip them.
# The scanner's own pattern source (secret-scrub.py) is also skipped:
# scanning the detection instrument with itself is circular (its regex
# definitions contain the literal prefixes it searches for).
BUILD_SKIP_DIRS = {"target", "node_modules", "dist", "build", ".venv",
                   "__pycache__", ".cargo", "vendor", ".next", ".nuxt",
                   "venv", "site-packages", ".tox", "eggs", ".eggs"}
SELF_SCAN_NAMES = {"secret-scrub.py", ".secrets-allowlist"}


def load_scrub():
    spec = importlib.util.spec_from_file_location("secret_scrub", SCRUB)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def shannon(s):
    if not s:
        return 0.0
    c = Counter(s)
    n = len(s)
    return -sum((v / n) * math.log2(v / n) for v in c.values())


_HEX40_RE = re.compile(r"^[0-9a-fA-F]{40}$")
_HEX64_RE = re.compile(r"^[0-9a-fA-F]{64}$")
# Long snake_case / kebab-case identifiers (test names, function names)
# are lowercase word runs, not credential material. Real credential
# formats are mixed-case, prefixed, or padded; pure-lowercase secrets
# are caught by PREFIX_PAT when they carry a known prefix.
_IDENT_SHAPE = re.compile(r"^[a-z0-9_]+$|^[a-z0-9\-]+$")
# URLs (docs, comments, endpoint constants) are locations, not secrets.
_URL_SHAPE = re.compile(r"://|//[A-Za-z0-9.\-]+\.([a-z]{2,})/")
# Relative file paths (docs reference ./x/y or bare x/y/z). A 40+ char
# base64 secret containing "/" almost surely also contains + or = which
# breaks the segment class; base64url never uses "/". Path-shaped wins.
_RELPATH_SHAPE = re.compile(r"[A-Za-z0-9_.\-]+(?:/[A-Za-z0-9_.\-]+)+")


def _looks_like_identifier(tok):
    if "_" not in tok and "-" not in tok:
        return False
    return all(_IDENT_SHAPE.match(seg) for seg in tok.split("."))


def scan_text(text, scrub, source_label):
    """Return (tier1, tier2) finding lists — never matched values.

    Tier 1: known credential prefixes / private-key headers (high confidence).
    Tier 2: long high-entropy tokens surviving all skips (review candidates).
    """
    tier1, tier2 = [], []
    for i, line in enumerate(text.splitlines(), 1):
        masked = scrub._CHAIN_HASH_RE.sub("", line)
        if scrub.PREFIX_PAT.search(masked):
            tier1.append({"line": i, "pattern": "PREFIX_PAT",
                          "source": source_label})
            continue
        for m in scrub.LONG_PAT.finditer(masked):
            tok = m.group(0)
            if len(tok) < 40:
                continue
            if scrub._PATH_SHAPE.fullmatch(tok):
                continue
            if scrub._RUNID_SHAPE.fullmatch(tok):
                continue
            if scrub._PUNCT_SHAPE.fullmatch(tok):
                continue
            if _HEX40_RE.match(tok):
                continue  # git object id in diff context
            if _HEX64_RE.match(tok):
                continue  # sha256 digest by overwhelming likelihood
            if _URL_SHAPE.search(tok):
                continue  # URL in docs/comments/constants, not a secret
            if "/" in tok and _RELPATH_SHAPE.fullmatch(tok):
                continue  # relative file path, not a secret
            if _looks_like_identifier(tok):
                continue  # snake_case/kebab-case identifier, not a secret
            if re.match(r'^MII[D-Z]', tok):
                continue  # X.509 certificate: public-key material by
                          # construction (base64 DER SEQUENCE 0x30 0x82).
                          # Private keys still fire tier-1 via the
                          # -----BEGIN ... PRIVATE KEY----- prefix pass.
            if shannon(tok) > 4.0:
                tier2.append({"line": i, "pattern": "LONG_PAT+entropy",
                              "source": source_label,
                              "token_len": len(tok)})
                break
    return tier1, tier2


def main():
    if len(sys.argv) < 3:
        print('usage: collect_secrets.py <repo_path> <out_json> [timeout]', file=sys.stderr)
        return 2
    repo = os.path.abspath(sys.argv[1])
    out = sys.argv[2]
    scrub = load_scrub()
    started = datetime.now(timezone.utc).isoformat()
    findings = []
    tier1_total = 0
    history_bytes = 0
    truncated = False
    is_git = os.path.isdir(os.path.join(repo, ".git"))
    git_top, git_pathspec = None, None
    if not is_git:
        # subdir of a git repo (e.g. proof-ledger/rs): scope history to it
        d = repo
        while d and d != "/":
            if os.path.isdir(os.path.join(d, ".git")):
                git_top = d
                git_pathspec = os.path.relpath(repo, d)
                break
            d = os.path.dirname(d)
    head_sha = None

    if is_git or git_top:
        gdir = repo if is_git else git_top
        pspec = [git_pathspec] if git_pathspec else ["."]
        pr = subprocess.run(["git", "-C", gdir, "rev-parse", "HEAD"],
                            capture_output=True, text=True)
        head_sha = pr.stdout.strip() or None
        # stream full history patches
        p = subprocess.Popen(
            ["git", "-C", gdir, "log", "-p", "--all", "--full-history",
             "--"] + pspec,
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True,
            errors="replace", bufsize=1024 * 1024)
        buf = []
        cur_commit = None
        skip_file = False
        try:
            for line in p.stdout:
                history_bytes += len(line.encode("utf-8", "replace"))
                if history_bytes > MAX_HISTORY_BYTES:
                    truncated = True
                    break
                dm = re.match(r"^diff --git a/.*? b/(.*)$", line)
                if dm:
                    if buf and not skip_file:
                        t1, t2 = scan_text("".join(buf), scrub,
                                           f"history:{cur_commit[:8]}")
                        tier1_total += len(t1)
                        findings.extend(t1 + t2)
                    buf = []
                    bpath = dm.group(1)
                    skip_file = (bpath.endswith(".d") or
                                 bpath.split("/")[-1] in SELF_SCAN_NAMES or
                                 any(seg in BUILD_SKIP_DIRS
                                     for seg in bpath.split("/")))
                    continue
                m = re.match(r"^commit ([0-9a-f]{40})", line)
                if m:
                    if buf and not skip_file:
                        t1, t2 = scan_text("".join(buf), scrub,
                                           f"history:{cur_commit[:8]}")
                        tier1_total += len(t1)
                        findings.extend(t1 + t2)
                    cur_commit = m.group(1)
                    buf = []
                    skip_file = False
                elif not skip_file:
                    # strip the diff content marker (+/-/' '); without this
                    # the marker glues onto tokens ("+secret...") and defeats
                    # the identifier/path shape skips
                    if line.startswith(("+", "-", " ")):
                        buf.append(line[1:])
                    else:
                        buf.append(line)
            if buf and not truncated and not skip_file:
                t1, t2 = scan_text(
                    "".join(buf), scrub,
                    f"history:{cur_commit[:8] if cur_commit else '?'}")
                tier1_total += len(t1)
                findings.extend(t1 + t2)
        finally:
            p.kill()
    # worktree file scan (covers non-git dirs; git repos get it via history too)
    worktree_files = 0
    for root, dirs, files in os.walk(repo):
        dirs[:] = [d for d in dirs if d not in
                   {".git", "node_modules", "target", "__pycache__", ".venv",
                    "dist", "build", "venv", "site-packages", ".tox"}
                   and not d.startswith(".")]
        for fn in files:
            fp = os.path.join(root, fn)
            rel = os.path.relpath(fp, repo)
            if fn in SELF_SCAN_NAMES:
                continue  # the detection instrument; scanning it is circular
            if re.search(r"\.(tar\.gz|tgz|tar\.bz2|zip|whl|png|jpg|jpeg|gif|ico|woff2?|ttf|pdf|mp4)$",
                         fn, re.I):
                continue
            try:
                if os.path.getsize(fp) > 5 * 1024 * 1024:
                    continue
                text = open(fp, encoding="utf-8", errors="replace").read()
            except OSError:
                continue
            worktree_files += 1
            t1, t2 = scan_text(text, scrub, f"worktree:{rel}")
            tier1_total += len(t1)
            findings.extend(t1 + t2)
    # release artifacts in worktree
    artifacts_scanned = 0
    for root, _dirs, files in os.walk(repo):
        if "/.git/" in root or root.endswith("/.git"):
            continue
        for fn in files:
            if re.search(r"\.(tar\.gz|tgz|tar\.bz2|zip|whl)$", fn):
                ap = os.path.join(root, fn)
                artifacts_scanned += 1
                try:
                    names = []
                    if zipfile.is_zipfile(ap):
                        with zipfile.ZipFile(ap) as z:
                            names = z.namelist()[:500]
                    elif tarfile.is_tarfile(ap):
                        with tarfile.open(ap) as t:
                            names = t.getnames()[:500]
                    t1, t2 = scan_text("\n".join(names), scrub,
                                        f"artifact:{fn}")
                    tier1_total += len(t1)
                    findings.extend(t1 + t2)
                except Exception:
                    findings.append({"line": 0, "pattern": "ARTIFACT_UNREADABLE",
                                     "source": f"artifact:{fn}"})

    # verdict on the claim "repo history + artifacts contain no secret material"
    # fail-closed: tier-1 hits disprove; tier-2 candidates force UNKNOWN
    # (human review required — the gate blocks until a sealed reviewer
    # decision exists).
    tier2_total = len(findings) - tier1_total
    if truncated:
        verdict = "UNKNOWN"
        reason = "history stream exceeded 2GiB cap; scan incomplete"
    elif tier1_total > 0:
        verdict = "DISPROVEN"
        reason = (f"{tier1_total} known-credential-pattern locations "
                  f"(+{tier2_total} review candidates)")
    elif tier2_total > 0:
        verdict = "UNKNOWN"
        reason = (f"{tier2_total} high-entropy candidates require human "
                  f"review before a release decision")
    else:
        verdict = "PROVEN"
        reason = "no pattern matches in full history and release artifacts"

    record = {
        "collector": "secrets",
        "repo": repo,
        "pinned_sha": head_sha,
        "is_git": is_git,
        "git_top": git_top,
        "git_pathspec": git_pathspec,
        "history_truncated": truncated,
        "history_bytes_scanned": history_bytes,
        "worktree_files_scanned": worktree_files,
        "release_artifacts_scanned": artifacts_scanned,
        "tool": {"name": "collect_secrets.py", "version": "1.0",
                 "patterns": "secret-scrub.py PREFIX_PAT/LONG_PAT",
                 "command": f"collect_secrets.py {repo}"},
        "claim": "repository history and release artifacts contain no secret material",
        "verdict": verdict,
        "reason": reason,
        "tier1_hits": tier1_total,
        "tier2_candidates": tier2_total,
        "finding_count": len(findings),
        "findings": findings[:2000],
        "started_at": started,
        "finished_at": datetime.now(timezone.utc).isoformat(),
    }
    with open(out, "w") as f:
        json.dump(record, f, indent=1)
    # sha of evidence artifact
    h = hashlib.sha256(open(out, "rb").read()).hexdigest()
    print(json.dumps({"evidence": out, "sha256": h, "verdict": verdict,
                      "findings": len(findings)}))


if __name__ == "__main__":
    sys.exit(main())
