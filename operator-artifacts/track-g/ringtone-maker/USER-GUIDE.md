# ringtone-maker — user guide

Trim audio files down to ringtone length.

## What it does

`ringtone-maker` takes an input audio file and produces a ringtone of at
most N **seconds**. It uses **ffmpeg** when available (any input format);
otherwise it falls back to trimming **WAV** files directly.

## Usage

```sh
python3 ringtone.py song.mp3 --out ringtone.m4r
python3 ringtone.py song.wav --seconds 20 --start 45 --out ringtone.wav
```

- `input` — input audio file.
- `--out PATH` — output ringtone file (required).
- `--seconds N` — ringtone length in seconds (default 30).
- `--start N` — start offset in seconds (default 0).

## Notes

- With ffmpeg installed, input can be mp3, m4a, ogg, flac, etc.; output
  format follows the `--out` extension.
- Without ffmpeg, only WAV input/output is supported.
- The trim is a straight cut — no fades. Keep it short.
