# audio-summarizer — user guide

Extractive summaries of voice-memo transcripts, as bullet points.

## What it does

`audio-summarizer` reads a plain-text **transcript**, scores its
**sentences** by keyword frequency, and emits the top N as **bullets**.
The summaries are **extractive** — no model, no paraphrase; every bullet
is a verbatim sentence from the transcript.

## Usage

```sh
python3 summarizer.py memo.txt
python3 summarizer.py memo.txt --sentences 8 --out summary.txt
```

- `transcript` — plain-text transcript file (one or more sentences per line).
- `--sentences N` — number of bullets to emit (default 5).
- `--out PATH` — write summary to a file instead of stdout.

## How scoring works

Sentences are scored by word frequency: words that appear often in the
transcript count more. The top-scoring sentences, in their original
order, become the bullets. Because the summary is extractive, nothing is
invented — what you read is what was said.

## Notes

- Works best on transcripts of a few hundred words or more; very short
  transcripts summarize to themselves.
- No network, no model calls. Deterministic given the same transcript.
