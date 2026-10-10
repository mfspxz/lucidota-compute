"""Tests for ringtone-maker (ringtone.py). Run: python3 -m pytest test_ringtone.py -q"""
import math
import struct
import sys
import wave
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from ringtone import main

REQUIRED_GUIDE_KEYWORDS = ["ringtone-maker", "trim", "seconds", "ffmpeg", "WAV"]
RATE = 8000


def make_wav(path, seconds=10.0):
    n = int(seconds * RATE)
    frames = b"".join(
        struct.pack("<h", int(10000 * math.sin(2 * math.pi * 440 * i / RATE)))
        for i in range(n)
    )
    w = wave.open(str(path), "wb")
    w.setparams((1, 2, RATE, n, "NONE", "not compressed"))
    w.writeframes(frames)
    w.close()
    return path


def wav_seconds(path):
    w = wave.open(str(path), "rb")
    try:
        return w.getnframes() / w.getframerate()
    finally:
        w.close()


def test_trim_to_seconds(tmp_path, capsys):
    src = make_wav(tmp_path / "in.wav", seconds=10.0)
    dest = tmp_path / "ring.wav"
    assert main([str(src), "--out", str(dest), "--seconds", "3"]) == 0
    assert abs(wav_seconds(dest) - 3.0) < 0.01
    assert "wrote" in capsys.readouterr().out


def test_default_is_30s_cap(tmp_path):
    src = make_wav(tmp_path / "in.wav", seconds=60.0)
    dest = tmp_path / "ring.wav"
    assert main([str(src), "--out", str(dest)]) == 0
    assert wav_seconds(dest) <= 30.01


def test_start_offset(tmp_path):
    src = make_wav(tmp_path / "in.wav", seconds=10.0)
    dest = tmp_path / "ring.wav"
    assert main([str(src), "--out", str(dest), "--seconds", "2", "--start", "5"]) == 0
    assert abs(wav_seconds(dest) - 2.0) < 0.01


def test_short_input_not_padded(tmp_path):
    src = make_wav(tmp_path / "in.wav", seconds=2.0)
    dest = tmp_path / "ring.wav"
    assert main([str(src), "--out", str(dest), "--seconds", "30"]) == 0
    assert abs(wav_seconds(dest) - 2.0) < 0.01  # no padding beyond source


def test_start_beyond_length(tmp_path):
    src = make_wav(tmp_path / "in.wav", seconds=2.0)
    assert main([str(src), "--out", str(tmp_path / "r.wav"), "--start", "99"]) == 2


def test_missing_input(tmp_path):
    assert main([str(tmp_path / "nope.wav"), "--out", str(tmp_path / "r.wav")]) == 2


def test_bad_seconds(tmp_path):
    src = make_wav(tmp_path / "in.wav")
    assert main([str(src), "--out", str(tmp_path / "r.wav"), "--seconds", "0"]) == 2
    assert main([str(src), "--out", str(tmp_path / "r.wav"), "--start", "-1"]) == 2


def test_nonwav_no_ffmpeg_note(tmp_path):
    # without ffmpeg, non-WAV input is refused plainly (exit 2)
    import shutil
    if shutil.which("ffmpeg"):
        import pytest as _p
        _p.skip("ffmpeg present; fallback path not exercised")
    src = tmp_path / "in.mp3"
    src.write_bytes(b"fake")
    assert main([str(src), "--out", str(tmp_path / "r.m4r")]) == 2


def test_guide_keywords():
    guide = Path(__file__).parent / "USER-GUIDE.md"
    text = guide.read_text(encoding="utf-8")
    missing = [k for k in REQUIRED_GUIDE_KEYWORDS if k not in text]
    assert not missing, f"guide missing keywords: {missing}"
