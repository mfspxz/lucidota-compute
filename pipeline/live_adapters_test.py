"""Live adapter tests: GeminiDirectAdapter with an injected fake generator.

Run: cd ~/workspace/compute/pipeline && python3 -m pytest live_adapters_test.py -q

0 provider calls: every test injects _generate; the real gemini module is
never imported.
"""

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, ".")
from live_adapters import GeminiDirectAdapter, AdapterError, _build_prompt


def _env(**kw):
    base = {
        "envelope_id": "env-1",
        "tier": 3,
        "unit_ref": "t3-abc",
        "prompt_text": "Write the artifact.",
        "context_scope": {
            "item": {"goal_n": 1, "title": "T", "body": "B"},
        },
    }
    base.update(kw)
    return base


class _FileGen:
    """Fake generator that writes text to a temp file like the real one."""

    def __init__(self, tmp_path, text="artifact body"):
        self.tmp_path = tmp_path
        self.text = text
        self.prompts = []

    def __call__(self, prompt, max_tokens):
        self.prompts.append((prompt, max_tokens))
        p = self.tmp_path / "out.txt"
        p.write_text(self.text)
        return {
            "status": "success",
            "execution_id": "exec-9",
            "raw_output_ref": str(p),
            "output_tokens": 8,
            "cost": {"prompt_tokens": 40, "total_tokens": 48},
            "latency_ms": 900,
            "error": None,
        }


def test_ok_returns_contract(tmp_path):
    a = GeminiDirectAdapter(_generate=_FileGen(tmp_path),
                            usage_log=tmp_path / "u.jsonl")
    out = a.execute(_env())
    assert out["artifact_text"] == "artifact body"
    assert out["response"]["provider"] == "gemini-direct"
    assert out["response"]["usage"]["output_tokens"] == 8
    assert isinstance(out["elapsed_seconds"], float)


def test_rate_limited_raises(tmp_path):
    def gen(prompt, max_tokens):
        return {"status": "rate_limited", "error": {"message": "429"},
                "cost": {}, "execution_id": "e", "raw_output_ref": ""}
    a = GeminiDirectAdapter(_generate=gen, usage_log=tmp_path / "u.jsonl")
    with pytest.raises(AdapterError, match="rate_limited"):
        a.execute(_env())


def test_empty_text_raises(tmp_path):
    a = GeminiDirectAdapter(_generate=_FileGen(tmp_path, text=""),
                            usage_log=tmp_path / "u.jsonl")
    with pytest.raises(AdapterError, match="empty"):
        a.execute(_env())


def test_usage_log_written(tmp_path):
    log = tmp_path / "u.jsonl"
    a = GeminiDirectAdapter(_generate=_FileGen(tmp_path), usage_log=log)
    a.execute(_env(envelope_id="env-7", tier=2))
    lines = log.read_text().strip().split("\n")
    assert len(lines) == 1
    rec = json.loads(lines[0])
    assert rec["envelope_id"] == "env-7"
    assert rec["tier"] == 2
    assert rec["status"] == "success"
    # no credential material in the usage log
    blob = json.dumps(rec)
    assert "GEMINI" not in blob and "sk-" not in blob
    assert set(rec) == {"ts", "envelope_id", "tier", "provider", "model",
                        "status", "prompt_tokens", "output_tokens",
                        "latency_ms", "elapsed_s", "execution_id"}


def test_prompt_assembly_deterministic():
    p1 = _build_prompt(_env())
    p2 = _build_prompt(_env())
    assert p1 == p2
    assert "Write the artifact." in p1
    assert "goal_n" in p1
    assert "no preamble" in p1


def test_prompt_has_no_secret_material():
    p = _build_prompt(_env())
    low = p.lower()
    assert "api_key" not in low and "apikey" not in low
    assert "bearer" not in low
