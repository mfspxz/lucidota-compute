# voice-memo-log — user guide

A journal for voice memos: log them, search them, read them back.

## What it does

`voice-memo-log` stores voice memos as timestamped text entries in a log
directory (transcribe the audio elsewhere, log the text here). You can
list entries, **search** them by keyword, tag each with a **mood**, and
**readback** any entry aloud via text-to-speech when available.

## Usage

```sh
python3 memolog.py add "Called mom about Sunday" --mood grateful
python3 memolog.py list --n 5
python3 memolog.py search "dentist"
python3 memolog.py readback 3
```

Subcommands:

- `add <text> [--mood M]` — log a memo with the current timestamp.
- `list [--n N]` — show the N most recent entries (default 10).
- `search <query>` — full-text search across the journal.
- `readback <id>` — read the entry aloud (falls back to printing it).

Options:

- `--logdir PATH` — log directory (default `~/.voice-memo-log`).

## Notes

- Entries are plain text files — one per memo — so the journal is
  grep-able and backup-friendly.
- Moods are free-form strings; use them consistently for better recall.
- No network. Transcription is yours to do elsewhere; this is the log.
