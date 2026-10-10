# podcast-clipper — user guide

Find highlight clips in a transcript, with timestamps.

## What it does

`podcast-clipper` reads a transcript (lines of `[MM:SS] text`; lines
without a timestamp get synthetic ones from word position at 130 wpm),
scores sliding windows of sentences against your keywords, and reports
the top-scoring windows as **highlights** with **timestamps**.

## Usage

```sh
python3 clipper.py episode.txt --keywords launch,beta
python3 clipper.py episode.txt --keywords launch --window 5 --top 3 --out clips.txt
```

- `transcript` — transcript file.
- `--keywords` — comma-separated **keywords** to hunt for (required).
- `--window N` — sentences per scoring window (default 3).
- `--top N` — max clips to report (default 5).
- `--out PATH` — write clips to a file instead of stdout.

## How scoring works

Each window of N sentences is scored by keyword hits (case-insensitive).
Windows are ranked by score and the top N are printed with their start
and end timestamps, so you can jump straight to the moment in the audio.

## Notes

- Timestamps come from the transcript; synthetic ones are approximate
  (word position ÷ 130 wpm).
- No network, no model calls. Deterministic given the same input.
