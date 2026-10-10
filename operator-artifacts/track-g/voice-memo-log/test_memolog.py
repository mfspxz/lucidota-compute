"""Tests for voice-memo-log (memolog.py). Run: python3 -m pytest test_memolog.py -q"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from memolog import main, load_entries

REQUIRED_GUIDE_KEYWORDS = ["voice-memo-log", "journal", "mood", "search", "readback"]


def ld(tmp_path):
    return ["--logdir", str(tmp_path / "log")]


def test_add_and_list(tmp_path, capsys):
    assert main(["add", "buy milk tomorrow", "--mood", "Calm"] + ld(tmp_path)) == 0
    assert main(["list"] + ld(tmp_path)) == 0
    out = capsys.readouterr().out
    assert "buy milk tomorrow" in out and "[calm]" in out  # mood normalized


def test_id_is_stable_and_short(tmp_path, capsys):
    main(["add", "hello"] + ld(tmp_path))
    entries = load_entries(tmp_path / "log")
    assert len(entries) == 1
    assert len(entries[0]["id"]) == 12
    assert "T" in entries[0]["ts"]  # ISO timestamp


def test_list_n_limit(tmp_path, capsys):
    for i in range(5):
        main(["add", f"memo {i}"] + ld(tmp_path))
    assert main(["list", "--n", "2"] + ld(tmp_path)) == 0
    out = capsys.readouterr().out
    assert "memo 4" in out and "memo 0" not in out


def test_search(tmp_path, capsys):
    main(["add", "dentist appointment friday"] + ld(tmp_path))
    main(["add", "grocery run"] + ld(tmp_path))
    assert main(["search", "DENTIST"] + ld(tmp_path)) == 0  # case-insensitive
    out = capsys.readouterr().out
    assert "dentist" in out and "grocery" not in out


def test_search_no_matches(tmp_path, capsys):
    main(["add", "hello"] + ld(tmp_path))
    assert main(["search", "zzz-nope"] + ld(tmp_path)) == 0
    assert "(no matches)" in capsys.readouterr().out


def test_search_mood(tmp_path, capsys):
    main(["add", "ran five k", "--mood", "energetic"] + ld(tmp_path))
    assert main(["search", "energetic"] + ld(tmp_path)) == 0
    assert "ran five k" in capsys.readouterr().out


def test_persistence_across_invocations(tmp_path):
    main(["add", "first"] + ld(tmp_path))
    main(["add", "second"] + ld(tmp_path))
    assert len(load_entries(tmp_path / "log")) == 2


def test_readback_missing_id(tmp_path):
    main(["add", "hello"] + ld(tmp_path))
    assert main(["readback", "deadbeef"] + ld(tmp_path)) == 2


def test_readback_no_tts_prints_text(tmp_path, capsys, monkeypatch):
    import shutil
    monkeypatch.setattr(shutil, "which", lambda *_: None)
    main(["add", "read me aloud"] + ld(tmp_path))
    mid = load_entries(tmp_path / "log")[0]["id"]
    assert main(["readback", mid] + ld(tmp_path)) == 0
    out = capsys.readouterr().out
    assert "read me aloud" in out


def test_corrupt_lines_skipped(tmp_path):
    d = tmp_path / "log"
    d.mkdir()
    (d / "memos.jsonl").write_text('{"id": "x"}\nnot json\n{"id": "ab", "text": "ok"}\n')
    assert len(load_entries(d)) == 1


def test_guide_keywords():
    guide = Path(__file__).parent / "USER-GUIDE.md"
    text = guide.read_text(encoding="utf-8")
    missing = [k for k in REQUIRED_GUIDE_KEYWORDS if k not in text]
    assert not missing, f"guide missing keywords: {missing}"
