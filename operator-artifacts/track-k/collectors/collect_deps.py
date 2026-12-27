#!/usr/bin/env python3
"""collect_deps.py — dependency inventory evidence collector (deterministic).

Parses lockfiles/manifests WITHOUT network access. Records each manifest's
sha256 plus parsed (name, version) pairs.

Usage: collect_deps.py <repo_path> <out_json>
Exit 0 always (verdict is in the JSON).
"""
import hashlib
import json
import os
import re
import sys
from datetime import datetime, timezone

try:
    import tomllib
except ImportError:
    tomllib = None


def parse_cargo_lock(path):
    deps = []
    if tomllib is None:
        return deps, "tomllib unavailable"
    try:
        data = tomllib.load(open(path, "rb"))
        for p in data.get("package", []):
            deps.append({"name": p.get("name"), "version": p.get("version"),
                         "source": p.get("source", "local")})
        return deps, None
    except Exception as e:
        return [], str(e)


def parse_package_lock(path):
    deps = []
    try:
        data = json.load(open(path))
        pkgs = data.get("packages", {})
        if pkgs:
            for k, v in pkgs.items():
                if k and k != "":
                    name = k.split("node_modules/")[-1]
                    deps.append({"name": name, "version": v.get("version")})
        else:
            for k, v in data.get("dependencies", {}).items():
                deps.append({"name": k, "version": v.get("version")})
        return deps, None
    except Exception as e:
        return [], str(e)


def parse_requirements(path):
    deps = []
    try:
        for line in open(path, errors="replace"):
            line = line.strip()
            if not line or line.startswith("#") or line.startswith("-"):
                continue
            m = re.match(r"([A-Za-z0-9_.\-]+)\s*(?:[=<>!~]+)\s*([A-Za-z0-9_.\-+*]+)?", line)
            if m:
                deps.append({"name": m.group(1), "version": m.group(2)})
        return deps, None
    except Exception as e:
        return [], str(e)


def parse_go_mod(path):
    deps = []
    try:
        in_req = False
        for line in open(path, errors="replace"):
            s = line.strip()
            if s.startswith("require ("):
                in_req = True
                continue
            if in_req and s == ")":
                in_req = False
                continue
            m = re.match(r"([A-Za-z0-9_.\-/]+)\s+(v[0-9][A-Za-z0-9_.\-+]*)", s)
            if m and (in_req or s.startswith("require ")):
                deps.append({"name": m.group(1), "version": m.group(2)})
        return deps, None
    except Exception as e:
        return [], str(e)


PARSERS = {
    "Cargo.lock": parse_cargo_lock,
    "package-lock.json": parse_package_lock,
    "requirements.txt": parse_requirements,
    "requirements-lock.txt": parse_requirements,
    "go.mod": parse_go_mod,
}


def main():
    if len(sys.argv) < 3:
        print('usage: collect_deps.py <repo_path> <out_json> [timeout]', file=sys.stderr)
        return 2
    repo = os.path.abspath(sys.argv[1])
    out = sys.argv[2]
    started = datetime.now(timezone.utc).isoformat()
    manifests = []
    for root, dirs, files in os.walk(repo):
        dirs[:] = [d for d in dirs if d not in
                   {".git", "node_modules", "target", "__pycache__", ".venv"}]
        for fn in files:
            if fn in PARSERS:
                fp = os.path.join(root, fn)
                rel = os.path.relpath(fp, repo)
                data = open(fp, "rb").read()
                deps, err = PARSERS[fn](fp)
                manifests.append({
                    "path": rel,
                    "sha256": hashlib.sha256(data).hexdigest(),
                    "dep_count": len(deps),
                    "parse_error": err,
                    "deps": deps[:2000],
                })
    total = sum(m["dep_count"] for m in manifests)
    record = {
        "collector": "deps",
        "repo": repo,
        "tool": {"name": "collect_deps.py", "version": "1.0",
                 "command": f"collect_deps.py {repo}",
                 "note": "lockfile/manifest parsing only; no network"},
        "manifests": manifests,
        "manifest_count": len(manifests),
        "total_dep_entries": total,
        "claim": "repository dependency inventory is enumerated",
        "verdict": "PROVEN" if manifests else "UNKNOWN",
        "reason": f"{len(manifests)} manifest(s), {total} entries" if manifests
                  else "no recognized lockfiles/manifests found",
        "started_at": started,
        "finished_at": datetime.now(timezone.utc).isoformat(),
    }
    with open(out, "w") as f:
        json.dump(record, f, indent=1)
    h = hashlib.sha256(open(out, "rb").read()).hexdigest()
    print(json.dumps({"evidence": out, "sha256": h,
                      "manifests": len(manifests), "deps": total}))


if __name__ == "__main__":
    sys.exit(main())
