#!/usr/bin/env python3
"""media-tagger: tag photo files with sidecar JSON tags.

Tags live in a sidecar file next to the media: <file>.tags.json
containing {"tags": ["sunset", "beach"]}. The media file itself is
never modified.

Usage:
  tagger add <file> <tag> [tag ...]   add tags to a file
  tagger remove <file> <tag> [tag ...] remove tags from a file
  tagger list <file>                   list a file's tags
  tagger search <dir> <tag>            list files under dir having tag
"""

import argparse
import json
import sys
from pathlib import Path


def sidecar(path):
    return Path(str(path) + ".tags.json")


def load_tags(path):
    """Return the tag list for path; [] when missing or unreadable."""
    sp = sidecar(path)
    if not sp.exists():
        return []
    try:
        data = json.loads(sp.read_text(encoding="utf-8"))
    except (OSError, ValueError, UnicodeError):
        return []
    tags = data.get("tags", [])
    return [t for t in tags if isinstance(t, str)]


def save_tags(path, tags):
    """Normalize (strip/lower/dedupe, order-preserving) and write."""
    seen = []
    for t in tags:
        t = t.strip().lower()
        if t and t not in seen:
            seen.append(t)
    sidecar(path).write_text(json.dumps({"tags": seen}, indent=2) + "\n",
                             encoding="utf-8")


def fail(msg):
    print(f"error: {msg}", file=sys.stderr)
    return 2


def cmd_add(a):
    if not Path(a.file).is_file():
        return fail(f"no such file: {a.file}")
    tags = load_tags(a.file)
    for t in a.tags:
        tn = t.strip().lower()
        if tn and tn not in tags:
            tags.append(tn)
    save_tags(a.file, tags)
    print(f"{a.file}: {', '.join(load_tags(a.file))}")
    return 0


def cmd_remove(a):
    if not Path(a.file).is_file():
        return fail(f"no such file: {a.file}")
    drop = {t.strip().lower() for t in a.tags}
    tags = [t for t in load_tags(a.file) if t not in drop]
    save_tags(a.file, tags)
    print(f"{a.file}: {', '.join(tags) if tags else '(no tags)'}")
    return 0


def cmd_list(a):
    if not Path(a.file).is_file():
        return fail(f"no such file: {a.file}")
    tags = load_tags(a.file)
    print(", ".join(tags) if tags else "(no tags)")
    return 0


def cmd_search(a):
    d = Path(a.dir)
    if not d.is_dir():
        return fail(f"no such directory: {a.dir}")
    want = a.tag.strip().lower()
    hits = []
    for media in sorted(d.rglob("*")):
        if not media.is_file() or media.name.endswith(".tags.json"):
            continue
        if want in load_tags(media):
            hits.append(str(media))
    print("\n".join(hits) if hits else "(no matches)")
    return 0


def build_parser():
    p = argparse.ArgumentParser(prog="tagger", description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("add", help="add tags to a file")
    s.add_argument("file"); s.add_argument("tags", nargs="+")
    s.set_defaults(fn=cmd_add)
    s = sub.add_parser("remove", help="remove tags from a file")
    s.add_argument("file"); s.add_argument("tags", nargs="+")
    s.set_defaults(fn=cmd_remove)
    s = sub.add_parser("list", help="list a file's tags")
    s.add_argument("file")
    s.set_defaults(fn=cmd_list)
    s = sub.add_parser("search", help="find files with a tag under a dir")
    s.add_argument("dir"); s.add_argument("tag")
    s.set_defaults(fn=cmd_search)
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
