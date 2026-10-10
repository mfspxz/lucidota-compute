"""Tests for album-curator (curator.py). Run: python3 -m pytest test_curator.py -q"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from curator import main, curate, scan_images, load_tags

REQUIRED_GUIDE_KEYWORDS = ["album-curator", "manifest", "diverse", "tags", "round-robin"]


def make_album(d, spec):
    """spec: {filename: [tags]} — writes fake images + sidecars."""
    for name, tags in spec.items():
        (d / name).write_bytes(b"\xff\xd8fake")
        if tags:
            (d / (name + ".tags.json")).write_text(json.dumps({"tags": tags}))


def test_diverse_round_robin(tmp_path, capsys):
    make_album(tmp_path, {
        "b1.jpg": ["beach"], "b2.jpg": ["beach"], "b3.jpg": ["beach"],
        "m1.jpg": ["mountain"], "c1.jpg": ["city"],
    })
    dest = tmp_path / "album.json"
    assert main([str(tmp_path), "--size", "3", "--out", str(dest)]) == 0
    manifest = json.loads(dest.read_text())
    files = [Path(e["file"]).name for e in manifest["photos"]]
    assert len(files) == 3
    # round-robin: one per tag before any tag repeats
    assert sorted(files) == ["b1.jpg", "c1.jpg", "m1.jpg"]


def test_size_cap(tmp_path):
    make_album(tmp_path, {f"p{i}.jpg": ["t"] for i in range(10)})
    dest = tmp_path / "album.json"
    assert main([str(tmp_path), "--size", "4", "--out", str(dest)]) == 0
    assert len(json.loads(dest.read_text())["photos"]) == 4


def test_untagged_fill_remainder(tmp_path):
    make_album(tmp_path, {"t1.jpg": ["beach"], "u1.jpg": [], "u2.jpg": []})
    dest = tmp_path / "album.json"
    assert main([str(tmp_path), "--size", "3", "--out", str(dest)]) == 0
    assert len(json.loads(dest.read_text())["photos"]) == 3


def test_manifest_schema(tmp_path):
    make_album(tmp_path, {"a.jpg": ["beach", "sunset"]})
    dest = tmp_path / "album.json"
    main([str(tmp_path), "--size", "5", "--out", str(dest)])
    manifest = json.loads(dest.read_text())
    assert set(manifest) == {"photos"}
    entry = manifest["photos"][0]
    assert set(entry) == {"file", "tags"}
    assert entry["tags"] == ["beach", "sunset"]


def test_ignores_sidecars_and_nonimages(tmp_path):
    make_album(tmp_path, {"a.jpg": ["x"]})
    (tmp_path / "notes.txt").write_text("hello")
    assert len(scan_images(tmp_path)) == 1


def test_missing_dir(tmp_path):
    assert main([str(tmp_path / "nodir"), "--out", str(tmp_path / "a.json")]) == 2


def test_bad_size(tmp_path):
    make_album(tmp_path, {"a.jpg": ["x"]})
    assert main([str(tmp_path), "--size", "0", "--out", str(tmp_path / "a.json")]) == 2


def test_curate_no_photos():
    assert curate([], 5) == []


def test_guide_keywords():
    guide = Path(__file__).parent / "USER-GUIDE.md"
    text = guide.read_text(encoding="utf-8")
    missing = [k for k in REQUIRED_GUIDE_KEYWORDS if k not in text]
    assert not missing, f"guide missing keywords: {missing}"
