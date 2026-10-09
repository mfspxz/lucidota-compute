"""Red-team cycle 8D: driver --live DeepSeek adapter hostile inputs.

DS-1 [MED] FIXED: no prompt-length guard -- a multi-MB prompt_text was
    sent to the provider unbounded (cost bomb). Now fail-closed at
    MAX_PROMPT_CHARS via AdapterError, before any provider call.
DS-2 [LOW] FIXED: _build_prompt leaked raw TypeError/AttributeError on
    hostile envelopes (unserializable scope, non-dict envelope) instead
    of the adapter contract's AdapterError. (worker.py contained these
    as named attempts, but the contract was violated.)
DS-3 [LOW] FIXED: _pace fail-open on NaN clock (wait=NaN skipped the
    sleep). Now holds the full interval.

Recorded, not patched (R20): _read_text honors any raw_output_ref path
    (e.g. /etc/passwd) from the ex dict. Production ex dicts are built
    by _deepseek_request from uuid paths, and the only other source is
    the test-only _generate seam -- no untrusted prod path exists.
    Tightening the contract would break the existing seam tests; if ex
    ever comes from an untrusted source, contain refs to ADAPTERS_DIR.

0 provider calls (seam / injected fakes only).
"""

import math
import sys
from pathlib import Path

import pytest

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import live_adapters as la  # noqa: E402


def _env(**kw):
    e = {"envelope_id": "e1", "tier": 3, "prompt_text": "Write prose.",
         "context_scope": {"item": "widget", "objective": "draft"}}
    e.update(kw)
    return e


def _ok_gen(text="artifact body"):
    def _g(prompt, max_tokens):
        return {"status": "success", "execution_id": "x",
                "raw_output_ref": "", "output_tokens": 8,
                "reasoning_tokens": 2,
                "cost": {"prompt_tokens": 40, "total_tokens": 50},
                "latency_ms": 100, "error": None,
                "_text": text}
    return _g


def test_8d_cost_bomb_refused(tmp_path):
    """5MB prompt_text: AdapterError, provider never touched."""
    calls = []

    def _g(prompt, max_tokens):
        calls.append(prompt)
        return _ok_gen()(prompt, max_tokens)

    a = la.DeepSeekDirectAdapter(_generate=_g,
                                 usage_log=tmp_path / "u.jsonl")
    with pytest.raises(la.AdapterError, match="over budget"):
        a.execute(_env(prompt_text="x" * (5 * 1024 * 1024)))
    assert calls == []


def test_8d_prompt_cap_boundary(tmp_path):
    """Exactly MAX_PROMPT_CHARS passes; one more char refuses."""
    overhead = len(la._build_prompt(_env(prompt_text="")))
    at_cap = "x" * (la.MAX_PROMPT_CHARS - overhead)
    a = la.DeepSeekDirectAdapter(
        _generate=lambda p, m: {"status": "success", "execution_id": "x",
                                "raw_output_ref": "", "output_tokens": 1,
                                "reasoning_tokens": 0, "cost": {},
                                "latency_ms": 1, "error": None,
                                "_text": "ok"},
        usage_log=tmp_path / "u.jsonl")
    # _build_prompt boundary directly (execute needs a readable ref;
    # the seam path is covered by test_8d_cost_bomb_refused).
    la._build_prompt(_env(prompt_text=at_cap))  # exactly cap: ok
    with pytest.raises(la.AdapterError, match="over budget"):
        la._build_prompt(_env(prompt_text=at_cap + "x"))


def test_8d_hostile_envelope_shapes(tmp_path):
    a = la.DeepSeekDirectAdapter(_generate=_ok_gen(),
                                 usage_log=tmp_path / "u.jsonl")
    with pytest.raises(la.AdapterError, match="malformed envelope"):
        a.execute(["not", "a", "dict"])
    with pytest.raises(la.AdapterError, match="malformed envelope"):
        a.execute(_env(context_scope={"item": {"un", "serializable"}}))
    # Degenerate-but-harmless shapes: no crash, no raw escape.
    la._build_prompt(_env(context_scope=["a", "list"]))
    la._build_prompt(_env(prompt_text={"odd": "type"}))


def test_8d_pace_nan_clock(tmp_path):
    """NaN clock: fail closed, hold the full interval."""
    sleeps = []
    seq = iter([100.0, 100.0, float("nan"), 100.0])

    def _now():
        return next(seq)

    a = la.DeepSeekDirectAdapter(_generate=_ok_gen(),
                                 usage_log=tmp_path / "u.jsonl",
                                 now_fn=_now,
                                 sleep_fn=lambda s: sleeps.append(s))
    a._pace()  # sets _last_call_t = 100.0
    a._pace()  # now=NaN -> wait=NaN -> full interval
    assert sleeps == [la.DEEPSEEK_MIN_INTERVAL_S]


def test_8d_empty_success_still_refused(tmp_path):
    """Behavior lock: success with empty visible text stays refused
    (CoT ate the budget) -- the fail-closed empty guard is intact."""
    def _g(prompt, max_tokens):
        return {"status": "success", "execution_id": "x",
                "raw_output_ref": "", "output_tokens": 64,
                "reasoning_tokens": 64, "cost": {},
                "latency_ms": 100, "error": None}

    a = la.DeepSeekDirectAdapter(_generate=_g,
                                 usage_log=tmp_path / "u.jsonl")
    with pytest.raises(la.AdapterError, match="empty"):
        a.execute(_env())
