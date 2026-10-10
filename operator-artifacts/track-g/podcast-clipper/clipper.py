#!/usr/bin/env python3
"""podcast-clipper: find highlight clips in a transcript.

Reads a transcript (lines of "[MM:SS] text"; lines without a timestamp
get synthetic ones from word position at 130 wpm), scores sliding
windows of sentences by keyword hits, merges overlapping winners, and
emits a clip list with start/end timestamps.

Usage:
  clip transcript.txt --keywords "launch,beta" [--window 3] [--top 5] [--out clips.md]
"""

import argparse
import re
import sys
from pathlib import Path

_TS = re.compile(r"^\[(\d+):(\d{2})\]\s*(.*)$")
_WORD = re.compile(r"[a-z0-9']+")
WPM = 130


def parse_transcript(text):
    """Return [(start_seconds, text)] — synthetic timestamps when missing."""
    segs = []
    words_seen = 0
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        m = _TS.match(line)
        if m:
            start = int(m.group(1)) * 60 + int(m.group(2))
            body = m.group(3).strip()
        else:
            start = int(words_seen / WPM * 60)
            body = line
        if body:
            segs.append((start, body))
            words_seen += len(_WORD.findall(body))
    return segs


def score_windows(segs, keywords, window):
    kw = {k.strip().lower() for k in keywords.split(",") if k.strip()}
    if not kw or not segs:
        return []
    scored = []
    for i in range(len(segs)):
        chunk = segs[i:i + window]
        hits = sum(1 for _, t in chunk
                   for w in _WORD.findall(t.lower()) if w in kw)
        scored.append((hits, i))
    return scored


def pick_clips(segs, scored, window, top):
    winners = sorted(scored, key=lambda t: (-t[0], t[1]))
    picked = []
    used = set()
    for hits, i in winners:
        if hits <= 0 or len(picked) >= top:
            break
        span = set(range(i, min(i + window, len(segs))))
        if span & used:
            continue  # overlapping winner already taken
        used |= span
        picked.append((segs[i][0], segs[min(i + window - 1, len(segs) - 1)][0], i, hits))
    picked.sort(key=lambda c: c[2])
    return picked


def fmt_ts(s):
    return f"{s // 60:02d}:{s % 60:02d}"


def render(segs, clips, window):
    lines = []
    for start, end, i, hits in clips:
        body = " ".join(t for _, t in segs[i:i + window])
        lines.append(f"## Clip {fmt_ts(start)} - {fmt_ts(end)} ({hits} keyword hits)\n{body}\n")
    return "\n".join(lines)


def fail(msg):
    print(f"error: {msg}", file=sys.stderr)
    return 2


def main(argv=None):
    ap = argparse.ArgumentParser(prog="clip", description=__doc__.splitlines()[0])
    ap.add_argument("transcript", help="transcript file")
    ap.add_argument("--keywords", required=True, help="comma-separated keywords")
    ap.add_argument("--window", type=int, default=3, help="sentences per window")
    ap.add_argument("--top", type=int, default=5, help="max clips")
    ap.add_argument("--out", default=None, help="write clips to file")
    a = ap.parse_args(argv)
    p = Path(a.transcript)
    if not p.is_file():
        return fail(f"no such file: {a.transcript}")
    if a.window <= 0 or a.top <= 0:
        return fail("--window and --top must be positive")
    try:
        text = p.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as e:
        return fail(f"cannot read {a.transcript}: {e}")
    segs = parse_transcript(text)
    if not segs:
        print("(no segments found)")
        return 0
    scored = score_windows(segs, a.keywords, a.window)
    clips = pick_clips(segs, scored, a.window, a.top)
    out = render(segs, clips, a.window) if clips else "(no keyword hits)\n"
    if a.out:
        try:
            Path(a.out).write_text(out, encoding="utf-8")
        except OSError as e:
            return fail(f"cannot write {a.out}: {e}")
    else:
        sys.stdout.write(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
