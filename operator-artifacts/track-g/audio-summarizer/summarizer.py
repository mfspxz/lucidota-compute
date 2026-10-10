#!/usr/bin/env python3
"""audio-summarizer: extractive summaries of voice-memo transcripts.

Reads a plain-text transcript, scores sentences by keyword frequency
(extractive — no model, no paraphrase; every bullet is a verbatim
sentence from the source), and prints the top N as bullets with their
source positions.

Usage:
  summarize transcript.txt [--sentences N] [--out summary.md]
"""

import argparse
import re
import sys
from pathlib import Path

STOPWORDS = frozenset(
    "a an the and or but if then else when while of at by for with about "
    "into through during before after above below to from up down in out on "
    "off over under again further once here there all any both each few more "
    "most other some such no nor not only own same so than too very can will "
    "just don should now i me my we our you your he him his she her it its "
    "they them their this that these those am is are was were be been being "
    "have has had having do does did doing would could ought im youre dont "
    "cant wont isnt arent wasnt werent".split()
)

_SENT_SPLIT = re.compile(r"(?<=[.!?])\s+")
_WORD = re.compile(r"[a-z0-9']+")


def split_sentences(text):
    parts = [s.strip() for s in _SENT_SPLIT.split(text.strip()) if s.strip()]
    return parts


def score_sentences(sentences):
    freq = {}
    for s in sentences:
        for w in _WORD.findall(s.lower()):
            if w not in STOPWORDS:
                freq[w] = freq.get(w, 0) + 1
    scored = []
    for i, s in enumerate(sentences):
        words = _WORD.findall(s.lower())
        content = [w for w in words if w not in STOPWORDS]
        score = sum(freq[w] for w in content) / max(len(content), 1)
        scored.append((score, i, s))
    return scored


def summarize(text, n=5):
    sentences = split_sentences(text)
    if not sentences:
        return []
    scored = score_sentences(sentences)
    # top-N by score (tie-break: earlier sentence wins), then restore order
    top = sorted(scored, key=lambda t: (-t[0], t[1]))[: max(n, 1)]
    return sorted(top, key=lambda t: t[1])


def render(picks):
    lines = [f"- (sentence {i + 1}) {s}" for _, i, s in picks]
    return "\n".join(lines) + ("\n" if lines else "")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="summarize", description=__doc__.splitlines()[0])
    ap.add_argument("transcript", help="plain-text transcript file")
    ap.add_argument("--sentences", type=int, default=5, help="bullets to emit")
    ap.add_argument("--out", default=None, help="write summary to file instead of stdout")
    a = ap.parse_args(argv)
    p = Path(a.transcript)
    if not p.is_file():
        print(f"error: no such file: {a.transcript}", file=sys.stderr)
        return 2
    try:
        text = p.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as e:
        print(f"error: cannot read {a.transcript}: {e}", file=sys.stderr)
        return 2
    out = render(summarize(text, a.sentences))
    if a.out:
        Path(a.out).write_text(out, encoding="utf-8")
    else:
        sys.stdout.write(out if out else "(no sentences found)\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
