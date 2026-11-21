"""Tiny contact notes: record fictional contacts with context notes.

Operator-authored deterministic artifact for track C cycle 15.
All sample data is fictional.
"""
import argparse
import json
import os
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

STORE = Path(os.environ.get("CONTACTNOTES_STORE",
             Path(__file__).parent / "contacts.jsonl"))


def add(name, note=""):
    name = name.strip()
    if not name:
        raise ValueError("name is required")
    rec = {"name": name, "note": note.strip(),
           "ts": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    STORE.parent.mkdir(parents=True, exist_ok=True)
    with open(STORE, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec) + "\n")
    return rec


def all():
    if not STORE.exists():
        return []
    return [json.loads(l) for l in STORE.read_text().splitlines() if l.strip()]


def main(argv=None):
    ap = argparse.ArgumentParser(prog="contactnotes")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("add")
    p.add_argument("name")
    p.add_argument("--note", default="")
    sub.add_parser("list")
    a = ap.parse_args(argv)
    try:
        if a.cmd == "add":
            r = add(a.name, a.note)
            print(f"recorded {r['name']}")
        else:
            for r in all():
                print(f"{r['name']}: {r['note']}")
        return 0
    except Exception as e:
        print(f"error: {e}", file=sys.stderr)
        return 1


def selftest():
    global STORE
    tmp = Path(tempfile.mkdtemp())
    old, STORE = STORE, tmp / "c.jsonl"
    try:
        add("Ada Testerson", note="met at hackathon")
        add("Bo Example")
        recs = all()
        assert len(recs) == 2 and recs[0]["name"] == "Ada Testerson"
        assert recs[1]["note"] == ""
        try:
            add("  ")
            raise AssertionError("should have raised")
        except ValueError:
            pass
        return True
    finally:
        STORE = old


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
        print("selftest ok")
    else:
        raise SystemExit(main())
