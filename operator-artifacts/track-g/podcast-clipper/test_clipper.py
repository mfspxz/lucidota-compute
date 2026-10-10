"""Tests for podcast-clipper (clipper.py). Run: python3 -m pytest test_clipper.py -q"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from clipper import main, parse_transcript, score_windows, pick_clips, fmt_ts

REQUIRED_GUIDE_KEYWORDS = ["podcast-clipper", "highlights", "timestamps", "window", "keywords"]

TRANSCRIPT = """[00:00] Welcome to the show, today we discuss the launch.
[00:30] The weather is pleasant this morning.
[01:00] Our launch timeline slipped because of beta feedback.
[01:30] In other news, the cafe downstairs reopened.
[02:00] Beta feedback was harsh but the launch is back on track.
[02:30] Thanks for listening, see you next week.
"""


def write_tx(tmp_path, text=TRANSCRIPT):
    p = tmp_path / "ep.txt"
    p.write_text(text)
    return p


def test_finds_keyword_windows(tmp_path, capsys):
    p = write_tx(tmp_path)
    assert main([str(p), "--keywords", "launch,beta", "--window", "2", "--top", "2"]) == 0
    out = capsys.readouterr().out
    assert out.count("## Clip") == 2
    assert "launch" in out.lower()


def test_timestamps_in_output(tmp_path, capsys):
    p = write_tx(tmp_path)
    assert main([str(p), "--keywords", "launch", "--top", "1"]) == 0
    out = capsys.readouterr().out
    assert "00:00" in out  # first window starts at 00:00


def test_no_overlapping_clips(tmp_path, capsys):
    p = write_tx(tmp_path)
    assert main([str(p), "--keywords", "launch,beta", "--window", "3", "--top", "5"]) == 0
    out = capsys.readouterr().out
    # winners must not share sentences: at most ceil(6/3)=2 non-overlapping
    assert out.count("## Clip") <= 2


def test_no_hits_message(tmp_path, capsys):
    p = write_tx(tmp_path)
    assert main([str(p), "--keywords", "zzz-nope", "--top", "3"]) == 0
    assert "(no keyword hits)" in capsys.readouterr().out


def test_out_file(tmp_path):
    p = write_tx(tmp_path)
    dest = tmp_path / "clips.md"
    assert main([str(p), "--keywords", "launch", "--out", str(dest)]) == 0
    assert "## Clip" in dest.read_text()


def test_synthetic_timestamps():
    segs = parse_transcript("First line here.\nSecond line here.")
    assert segs[0][0] == 0
    assert segs[1][0] >= 0  # word-position derived


def test_parse_real_timestamps():
    segs = parse_transcript("[01:05] hello\n[02:10] world")
    assert segs[0][0] == 65 and segs[1][0] == 130


def test_empty_transcript(tmp_path, capsys):
    p = write_tx(tmp_path, "  \n ")
    assert main([str(p), "--keywords", "x"]) == 0
    assert "(no segments found)" in capsys.readouterr().out


def test_missing_file(tmp_path):
    assert main([str(tmp_path / "nope.txt"), "--keywords", "x"]) == 2


def test_bad_flags(tmp_path):
    p = write_tx(tmp_path)
    assert main([str(p), "--keywords", "x", "--window", "0"]) == 2
    assert main([str(p), "--keywords", "x", "--top", "-1"]) == 2


def test_fmt_ts():
    assert fmt_ts(0) == "00:00" and fmt_ts(65) == "01:05" and fmt_ts(600) == "10:00"


def test_guide_keywords():
    guide = Path(__file__).parent / "USER-GUIDE.md"
    text = guide.read_text(encoding="utf-8")
    missing = [k for k in REQUIRED_GUIDE_KEYWORDS if k not in text]
    assert not missing, f"guide missing keywords: {missing}"
