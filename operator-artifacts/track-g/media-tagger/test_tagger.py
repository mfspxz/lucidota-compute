"""Tests for media-tagger (tagger.py). Run: python3 -m pytest test_tagger.py -q"""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
from tagger import main, load_tags, sidecar

REQUIRED_GUIDE_KEYWORDS = ["media-tagger", "sidecar", "tag", "search", "JSON"]


def make_photo(d, name="photo.jpg"):
    p = d / name
    p.write_bytes(b"\xff\xd8fakejpeg")
    return p


def test_add_and_list(tmp_path, capsys):
    photo = make_photo(tmp_path)
    assert main(["add", str(photo), "Sunset", "beach"]) == 0
    assert main(["list", str(photo)]) == 0
    out = capsys.readouterr().out
    assert "sunset" in out and "beach" in out  # normalized lowercase


def test_add_dedupes(tmp_path):
    photo = make_photo(tmp_path)
    assert main(["add", str(photo), "x", "X", " x "]) == 0
    assert load_tags(photo) == ["x"]


def test_add_missing_file(tmp_path):
    assert main(["add", str(tmp_path / "nope.jpg"), "x"]) == 2


def test_remove(tmp_path):
    photo = make_photo(tmp_path)
    main(["add", str(photo), "a", "b", "c"])
    assert main(["remove", str(photo), "b"]) == 0
    assert load_tags(photo) == ["a", "c"]


def test_remove_missing_file(tmp_path):
    assert main(["remove", str(tmp_path / "nope.jpg"), "x"]) == 2


def test_list_no_tags(tmp_path, capsys):
    photo = make_photo(tmp_path)
    assert main(["list", str(photo)]) == 0
    assert "(no tags)" in capsys.readouterr().out


def test_search(tmp_path, capsys):
    p1 = make_photo(tmp_path, "one.jpg")
    p2 = make_photo(tmp_path, "two.jpg")
    main(["add", str(p1), "beach"])
    main(["add", str(p2), "mountain"])
    capsys.readouterr()  # clear add output; assert on search output only
    assert main(["search", str(tmp_path), "BEACH"]) == 0  # case-insensitive
    out = capsys.readouterr().out
    assert "one.jpg" in out and "two.jpg" not in out


def test_search_skips_sidecars(tmp_path, capsys):
    photo = make_photo(tmp_path)
    main(["add", str(photo), "beach"])
    assert main(["search", str(tmp_path), "beach"]) == 0
    out = capsys.readouterr().out
    assert ".tags.json" not in out


def test_search_bad_dir(tmp_path):
    assert main(["search", str(tmp_path / "nodir"), "x"]) == 2


def test_sidecar_format(tmp_path):
    photo = make_photo(tmp_path)
    main(["add", str(photo), "sunset"])
    data = json.loads(sidecar(photo).read_text())
    assert data == {"tags": ["sunset"]}
    # media file itself untouched
    assert photo.read_bytes() == b"\xff\xd8fakejpeg"


def test_corrupt_sidecar_tolerated(tmp_path, capsys):
    photo = make_photo(tmp_path)
    sidecar(photo).write_text("not json{{{")
    assert main(["list", str(photo)]) == 0
    assert "(no tags)" in capsys.readouterr().out


def test_guide_keywords():
    guide = Path(__file__).parent / "USER-GUIDE.md"
    text = guide.read_text(encoding="utf-8")
    missing = [k for k in REQUIRED_GUIDE_KEYWORDS if k not in text]
    assert not missing, f"guide missing keywords: {missing}"
