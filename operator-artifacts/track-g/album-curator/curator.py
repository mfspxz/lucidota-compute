#!/usr/bin/env python3
"""album-curator: build a diverse photo album manifest from a directory.

Scans a directory for images, reads sidecar tag files (<file>.tags.json
— the media-tagger convention), and picks a diverse subset by
round-robin across tags so no single tag dominates the album. Untagged
photos fill remaining slots. Writes an album manifest (JSON).

Usage:
  curate <dir> --size N --out album.json
"""

import argparse
import json
import sys
from pathlib import Path

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".gif"}


def load_tags(path):
    sp = Path(str(path) + ".tags.json")
    if not sp.exists():
        return []
    try:
        data = json.loads(sp.read_text(encoding="utf-8"))
    except (OSError, ValueError, UnicodeError):
        return []
    tags = data.get("tags", [])
    return [t for t in tags if isinstance(t, str)]


def scan_images(d):
    return sorted(p for p in Path(d).rglob("*")
                  if p.is_file() and p.suffix.lower() in IMAGE_EXTS
                  and not p.name.endswith(".tags.json"))


def curate(photos, size):
    """Round-robin across tags for diversity; untagged fill the rest."""
    by_tag = {}
    untagged = []
    for p in photos:
        tags = load_tags(p)
        if not tags:
            untagged.append(p)
        for t in tags:
            by_tag.setdefault(t, []).append(p)
    picked, seen = [], set()
    tags = sorted(by_tag)
    i = 0
    while len(picked) < size and tags:
        t = tags[i % len(tags)]
        while by_tag[t] and by_tag[t][0] in seen:
            by_tag[t].pop(0)
        if by_tag[t]:
            p = by_tag[t].pop(0)
            if p not in seen:
                seen.add(p)
                picked.append(p)
        if all(not by_tag[t] or all(x in seen for x in by_tag[t]) for t in tags):
            break
        i += 1
        if i > size * len(tags) + len(tags):
            break
    for p in untagged:
        if len(picked) >= size:
            break
        if p not in seen:
            seen.add(p)
            picked.append(p)
    return picked[:size]


def main(argv=None):
    ap = argparse.ArgumentParser(prog="curate", description=__doc__.splitlines()[0])
    ap.add_argument("dir", help="directory of images")
    ap.add_argument("--size", type=int, default=10, help="max photos in album")
    ap.add_argument("--out", required=True, help="output manifest JSON path")
    a = ap.parse_args(argv)
    d = Path(a.dir)
    if not d.is_dir():
        print(f"error: no such directory: {a.dir}", file=sys.stderr)
        return 2
    if a.size <= 0:
        print("error: --size must be positive", file=sys.stderr)
        return 2
    photos = scan_images(d)
    picked = curate(photos, a.size)
    manifest = {"photos": [{"file": str(p), "tags": load_tags(p)} for p in picked]}
    try:
        out = Path(a.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    except OSError as e:
        print(f"error: cannot write manifest: {e}", file=sys.stderr)
        return 2
    print(f"curated {len(picked)} of {len(photos)} photos -> {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
