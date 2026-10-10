"""Tests for audio-summarizer (summarizer.py). Run: python3 -m pytest test_summarizer.py -q"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from summarizer import main, summarize, split_sentences

REQUIRED_GUIDE_KEYWORDS = ["audio-summarizer", "transcript", "sentences", "bullets", "extractive"]

TRANSCRIPT = (
    "The quarterly planning meeting covered the launch timeline. "
    "We agreed the launch timeline depends on the beta feedback. "
    "Sarah will compile the beta feedback by Friday. "
    "The weather was nice today. "
    "Action items: finalize the launch timeline and review beta feedback. "
    "I had coffee this morning."
)


def write_tx(tmp_path, text=TRANSCRIPT):
    p = tmp_path / "memo.txt"
    p.write_text(text)
    return p


def test_picks_topical_sentences(tmp_path, capsys):
    p = write_tx(tmp_path)
    assert main([str(p), "--sentences", "2"]) == 0
    out = capsys.readouterr().out
    assert out.count("- (sentence") == 2
    assert "launch timeline" in out  # keyword-dense sentences win


def test_verbatim_extractive(tmp_path, capsys):
    p = write_tx(tmp_path)
    assert main([str(p), "--sentences", "3"]) == 0
    out = capsys.readouterr().out
    for line in out.splitlines():
        body = line.split(") ", 1)[1]
        assert body in TRANSCRIPT  # every bullet verbatim from source


def test_sentence_count_respected(tmp_path, capsys):
    p = write_tx(tmp_path)
    assert main([str(p), "--sentences", "1"]) == 0
    assert capsys.readouterr().out.count("- (sentence") == 1


def test_out_file(tmp_path):
    p = write_tx(tmp_path)
    dest = tmp_path / "summary.md"
    assert main([str(p), "--out", str(dest)]) == 0
    assert dest.read_text().count("- (sentence") == 5


def test_empty_transcript(tmp_path, capsys):
    p = write_tx(tmp_path, "   \n  ")
    assert main([str(p)]) == 0
    assert "(no sentences found)" in capsys.readouterr().out


def test_missing_file(tmp_path):
    assert main([str(tmp_path / "nope.txt")]) == 2


def test_positions_ascending():
    picks = summarize(TRANSCRIPT, 3)
    idx = [i for _, i, _ in picks]
    assert idx == sorted(idx)  # source order restored


def test_split_sentences():
    assert len(split_sentences("Hello world. How are you? Fine!")) == 3


def test_guide_keywords():
    guide = Path(__file__).parent / "USER-GUIDE.md"
    text = guide.read_text(encoding="utf-8")
    missing = [k for k in REQUIRED_GUIDE_KEYWORDS if k not in text]
    assert not missing, f"guide missing keywords: {missing}"
