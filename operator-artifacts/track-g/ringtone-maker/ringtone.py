#!/usr/bin/env python3
"""ringtone-maker: trim audio files down to ringtone length.

Takes an input audio file and produces a <=30s ringtone. Uses ffmpeg
when available (any input format); otherwise falls back to a
pure-Python WAV trimmer (WAV input only).

Usage:
  mkring in.wav --out ring.m4r [--seconds 30] [--start 0]
"""

import argparse
import shutil
import subprocess
import sys
import wave
from pathlib import Path

DEFAULT_SECONDS = 30


def fail(msg):
    print(f"error: {msg}", file=sys.stderr)
    return 2


def trim_wav(src, dest, start_s, seconds):
    """Pure-Python WAV trim. Returns True on success."""
    try:
        w = wave.open(str(src), "rb")
    except (OSError, wave.Error) as e:
        print(f"error: cannot read WAV {src}: {e}", file=sys.stderr)
        return False
    try:
        params = w.getparams()
        rate = w.getframerate()
        total = w.getnframes()
        start_f = int(start_s * rate)
        want_f = int(seconds * rate)
        if start_f >= total:
            print(f"error: start {start_s}s beyond audio length", file=sys.stderr)
            return False
        w.setpos(start_f)
        frames = w.readframes(min(want_f, total - start_f))
    finally:
        w.close()
    try:
        o = wave.open(str(dest), "wb")
    except OSError as e:
        print(f"error: cannot write {dest}: {e}", file=sys.stderr)
        return False
    try:
        o.setparams(params)
        o.writeframes(frames)
    finally:
        o.close()
    return True


def trim_ffmpeg(src, dest, start_s, seconds):
    cmd = ["ffmpeg", "-y", "-v", "error", "-ss", str(start_s),
           "-i", str(src), "-t", str(seconds), str(dest)]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    if r.returncode != 0:
        print(f"error: ffmpeg failed: {r.stderr.strip()}", file=sys.stderr)
        return False
    return True


def main(argv=None):
    ap = argparse.ArgumentParser(prog="mkring", description=__doc__.splitlines()[0])
    ap.add_argument("input", help="input audio file")
    ap.add_argument("--out", required=True, help="output ringtone file")
    ap.add_argument("--seconds", type=float, default=DEFAULT_SECONDS,
                    help="ringtone length in seconds (default 30)")
    ap.add_argument("--start", type=float, default=0.0,
                    help="start offset in seconds (default 0)")
    a = ap.parse_args(argv)
    src = Path(a.input)
    if not src.is_file():
        return fail(f"no such file: {a.input}")
    if a.seconds <= 0:
        return fail("--seconds must be positive")
    if a.start < 0:
        return fail("--start must be non-negative")
    dest = Path(a.out)
    try:
        dest.parent.mkdir(parents=True, exist_ok=True)
    except OSError as e:
        return fail(f"cannot create output dir: {e}")
    if shutil.which("ffmpeg") and src.suffix.lower() != ".wav":
        ok = trim_ffmpeg(src, dest, a.start, a.seconds)
    else:
        if src.suffix.lower() != ".wav":
            return fail(f"no ffmpeg and not a WAV file: {a.input}")
        ok = trim_wav(src, dest, a.start, a.seconds)
    if not ok:
        return 2
    print(f"wrote {dest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
