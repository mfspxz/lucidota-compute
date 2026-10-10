#!/usr/bin/env python3
"""voice-memo-log: a journal for voice memos.

Log voice memos as timestamped text entries (transcribe elsewhere,
log here), list them, search them, and optionally read one back aloud
through a TTS CLI when installed. Entries persist in memos.jsonl
(one JSON object per line) in the log directory.

Usage:
  memolog add "text of the memo" [--mood WORD] [--logdir DIR]
  memolog list [--n N] [--logdir DIR]
  memolog search <query> [--logdir DIR]
  memolog readback <id> [--logdir DIR]
"""

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

DEFAULT_LOGDIR = str(Path.home() / ".voice-memo-log")


def logdir_of(a):
    d = Path(a.logdir)
    d.mkdir(parents=True, exist_ok=True)
    return d


def store(d):
    return d / "memos.jsonl"


def load_entries(d):
    p = store(d)
    if not p.exists():
        return []
    entries = []
    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if isinstance(e, dict) and "id" in e and "text" in e:
            entries.append(e)
    return entries


def make_id(ts, text):
    return hashlib.sha256(f"{ts}|{text}".encode("utf-8")).hexdigest()[:12]


def fail(msg):
    print(f"error: {msg}", file=sys.stderr)
    return 2


def cmd_add(a):
    d = logdir_of(a)
    ts = datetime.now(timezone.utc).isoformat(timespec="seconds")
    entry = {"id": make_id(ts, a.text), "ts": ts,
             "mood": (a.mood or "").strip().lower(), "text": a.text}
    with store(d).open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")
    print(f"logged {entry['id']}")
    return 0


def cmd_list(a):
    entries = load_entries(logdir_of(a))
    for e in entries[-a.n:]:
        mood = f" [{e['mood']}]" if e.get("mood") else ""
        print(f"{e['id']} {e['ts']}{mood}\n  {e['text']}")
    return 0


def cmd_search(a):
    q = a.query.lower()
    hits = [e for e in load_entries(logdir_of(a))
            if q in e["text"].lower() or q in e.get("mood", "")]
    for e in hits:
        print(f"{e['id']} {e['ts']}\n  {e['text']}")
    if not hits:
        print("(no matches)")
    return 0


def cmd_readback(a):
    entries = load_entries(logdir_of(a))
    match = [e for e in entries if e["id"].startswith(a.id)]
    if not match:
        return fail(f"no such memo: {a.id}")
    if len(match) > 1:
        return fail(f"ambiguous id prefix: {a.id}")
    tts = shutil.which("tts")
    if not tts:
        print("(no TTS CLI installed; entry text below)")
        print(match[0]["text"])
        return 0
    r = subprocess.run([tts, match[0]["text"]], capture_output=True,
                       text=True, timeout=120)
    if r.returncode != 0:
        return fail(f"tts failed: {r.stderr.strip()}")
    print(f"read back {match[0]['id']}")
    return 0


def build_parser():
    p = argparse.ArgumentParser(prog="memolog", description=__doc__.splitlines()[0])
    p.add_argument("--logdir", default=DEFAULT_LOGDIR, help="log directory")
    sub = p.add_subparsers(dest="cmd", required=True)

    def add_logdir(sp):
        # --logdir works before AND after the subcommand. SUPPRESS so a
        # subparser default never clobbers a value given pre-subcommand.
        sp.add_argument("--logdir", default=argparse.SUPPRESS,
                        help="log directory")

    s = sub.add_parser("add", help="log a memo")
    s.add_argument("text"); s.add_argument("--mood", default="")
    add_logdir(s)
    s.set_defaults(fn=cmd_add)
    s = sub.add_parser("list", help="list recent memos")
    s.add_argument("--n", type=int, default=10)
    add_logdir(s)
    s.set_defaults(fn=cmd_list)
    s = sub.add_parser("search", help="search memos")
    s.add_argument("query")
    add_logdir(s)
    s.set_defaults(fn=cmd_search)
    s = sub.add_parser("readback", help="read a memo aloud via TTS if installed")
    s.add_argument("id")
    add_logdir(s)
    s.set_defaults(fn=cmd_readback)
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
