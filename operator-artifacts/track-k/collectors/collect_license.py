#!/usr/bin/env python3
"""collect_license.py — license + provenance evidence collector (deterministic).

Inventories license files, classifies tree files by artifact type
(docs / code / schemas / fixtures / other), flags Creative-Commons text
covering code files, and records contributor provenance from git history.

Usage: collect_license.py <repo_path> <out_json>
Exit 0 always (verdict is in the JSON).
"""
import hashlib
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone

DOC_EXT = {".md", ".rst", ".txt", ".adoc"}
CODE_EXT = {".py", ".rs", ".js", ".ts", ".tsx", ".jsx", ".go", ".java",
            ".kt", ".c", ".h", ".cpp", ".hpp", ".rb", ".php", ".swift",
            ".cs", ".sh", ".sql"}
SCHEMA_EXT = {".json", ".yaml", ".yml", ".toml", ".graphql", ".gql",
              ".proto", ".avsc", ".xsd"}
SKIP_DIRS = {".git", "node_modules", "target", "__pycache__", ".venv",
             "dist", "build"}

CC_RE = re.compile(r"Creative Commons|CC-BY|CC BY", re.IGNORECASE)
SPDX_RE = re.compile(r"SPDX-License-Identifier:\s*([A-Za-z0-9+.\- ]+)")


def classify(path):
    _, ext = os.path.splitext(path.lower())
    base = os.path.basename(path).lower()
    if "fixture" in path.lower() or "testdata" in path.lower():
        return "fixtures"
    if ext in DOC_EXT:
        return "docs"
    if ext in CODE_EXT:
        return "code"
    if ext in SCHEMA_EXT:
        return "schemas"
    if base.startswith(("license", "copying", "notice")):
        return "license-file"
    return "other"


def main():
    if len(sys.argv) < 3:
        print('usage: collect_license.py <repo_path> <out_json> [timeout]', file=sys.stderr)
        return 2
    repo = os.path.abspath(sys.argv[1])
    out = sys.argv[2]
    started = datetime.now(timezone.utc).isoformat()
    counts = {"docs": 0, "code": 0, "schemas": 0, "fixtures": 0,
              "license-file": 0, "other": 0}
    license_files = []
    cc_hits = []
    is_git = os.path.isdir(os.path.join(repo, ".git"))
    head_sha = None
    contributors = None

    for root, dirs, files in os.walk(repo):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for fn in files:
            fp = os.path.join(root, fn)
            rel = os.path.relpath(fp, repo)
            kind = classify(rel)
            counts[kind] += 1
            if kind == "license-file":
                try:
                    data = open(fp, "rb").read()
                    h = hashlib.sha256(data).hexdigest()
                    head = data[:2000].decode("utf-8", "replace")
                    spdx = SPDX_RE.findall(head)
                    license_files.append({"path": rel, "sha256": h,
                                          "bytes": len(data),
                                          "spdx_ids": spdx[:5]})
                except OSError:
                    license_files.append({"path": rel, "error": "unreadable"})
            if kind in ("code", "schemas"):
                try:
                    head = open(fp, "rb").read(4000).decode("utf-8", "replace")
                    if CC_RE.search(head):
                        cc_hits.append(rel)
                except OSError:
                    pass

    if is_git:
        pr = subprocess.run(["git", "-C", repo, "rev-parse", "HEAD"],
                            capture_output=True, text=True)
        head_sha = pr.stdout.strip() or None
        lr = subprocess.run(
            ["git", "-C", repo, "log", "--format=%an <%ae>"],
            capture_output=True, text=True, errors="replace")
        if lr.returncode == 0:
            contributors = sorted(set(lr.stdout.splitlines()))

    # verdicts on two claims
    if not license_files:
        lic_verdict, lic_reason = "DISPROVEN", "no license file found"
    else:
        lic_verdict, lic_reason = "PROVEN", \
            f"{len(license_files)} license file(s) present"
    if cc_hits:
        cc_verdict, cc_reason = "DISPROVEN", \
            f"Creative-Commons text in {len(cc_hits)} code/schema files"
    else:
        cc_verdict, cc_reason = "PROVEN", \
            "no CC text detected in code/schema file headers"

    record = {
        "collector": "license",
        "repo": repo,
        "pinned_sha": head_sha,
        "is_git": is_git,
        "tool": {"name": "collect_license.py", "version": "1.0",
                 "command": f"collect_license.py {repo}"},
        "file_counts": counts,
        "license_files": license_files,
        "cc_in_code_files": cc_hits[:50],
        "contributors": contributors,
        "contributor_count": len(contributors) if contributors else None,
        "claims": [
            {"claim": "repository carries license terms",
             "verdict": lic_verdict, "reason": lic_reason},
            {"claim": "no blanket Creative-Commons grant covers code",
             "verdict": cc_verdict, "reason": cc_reason},
        ],
        "started_at": started,
        "finished_at": datetime.now(timezone.utc).isoformat(),
    }
    with open(out, "w") as f:
        json.dump(record, f, indent=1)
    h = hashlib.sha256(open(out, "rb").read()).hexdigest()
    print(json.dumps({"evidence": out, "sha256": h, "license_files": len(license_files),
                      "cc_hits": len(cc_hits)}))


if __name__ == "__main__":
    sys.exit(main())
