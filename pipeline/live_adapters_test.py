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
from live_adapters import _write_raw_output  # noqa: E402  (C17-002 seam)


_RAW_FIXTURES = []


@pytest.fixture(autouse=True)
def _clean_raw_fixtures():
    """The C17-002 containment requires seam fixtures to live in the real
    adapter raw dir; sweep them after each test."""
    yield
    for p in _RAW_FIXTURES:
        try:
            Path(p).unlink(missing_ok=True)
        except OSError:
            pass
    _RAW_FIXTURES.clear()


def _raw_fixture(stem, text):
    """Write a seam fixture the way the real provider path does."""
    p = _write_raw_output(f"c17t-{stem}", text)
    _RAW_FIXTURES.append(p)
    return p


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
        # C17-002: the seam must be faithful -- the real provider path
        # writes into the adapter raw dir, so the fixture does too.
        p = _raw_fixture(f"gem-{id(self):x}-{len(self.prompts)}",
                         self.text)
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
    """CHANGE-DETECTION: pins adapter response contract"""
    a = GeminiDirectAdapter(_generate=_FileGen(tmp_path),
                            usage_log=tmp_path / "u.jsonl")
    out = a.execute(_env())
    assert out["artifact_text"] == "artifact body"
    assert out["response"]["provider"] == "gemini-direct"
    assert out["response"]["usage"]["output_tokens"] == 8
    assert isinstance(out["elapsed_seconds"], float)


def test_rate_limited_raises(tmp_path):
    """PROPERTY: rate-limited raises fail-closed"""
    def gen(prompt, max_tokens):
        return {"status": "rate_limited", "error": {"message": "429"},
                "cost": {}, "execution_id": "e", "raw_output_ref": ""}
    a = GeminiDirectAdapter(_generate=gen, usage_log=tmp_path / "u.jsonl")
    with pytest.raises(AdapterError, match="rate_limited"):
        a.execute(_env())


def test_empty_text_raises(tmp_path):
    """PROPERTY: empty output raises"""
    a = GeminiDirectAdapter(_generate=_FileGen(tmp_path, text=""),
                            usage_log=tmp_path / "u.jsonl")
    with pytest.raises(AdapterError, match="empty"):
        a.execute(_env())


def test_usage_log_written(tmp_path):
    """MIXED: one line per call and no credential material are properties; exact field set is a pin"""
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
    assert set(rec) == {"ts", "envelope_id", "run_id", "tier", "provider",
                        "model", "status", "prompt_tokens", "output_tokens",
                        "latency_ms", "elapsed_s", "execution_id"}


def test_prompt_assembly_deterministic():
    """MIXED: determinism is a property; exact substrings are pins"""
    p1 = _build_prompt(_env())
    p2 = _build_prompt(_env())
    assert p1 == p2
    assert "Write the artifact." in p1
    assert "goal_n" in p1
    assert "no preamble" in p1


def test_prompt_has_no_secret_material():
    """PROPERTY: no secrets in prompts"""
    p = _build_prompt(_env())
    low = p.lower()
    assert "api_key" not in low and "apikey" not in low
    assert "bearer" not in low


# ---------------------------------------------------------------------------
# DeepSeekDirectAdapter tests (fake _generate; 0 provider calls)
# ---------------------------------------------------------------------------

from live_adapters import (  # noqa: E402
    DeepSeekDirectAdapter,
    DEEPSEEK_MAX_OUTPUT_TOKENS,
    DEEPSEEK_MIN_INTERVAL_S,
)


class _DsFileGen:
    """Fake DeepSeek generator with reasoning/visible split."""

    def __init__(self, tmp_path, text="prose artifact", reasoning=120):
        self.tmp_path = tmp_path
        self.text = text
        self.reasoning = reasoning
        self.calls = []  # (prompt, max_tokens)

    def __call__(self, prompt, max_tokens):
        self.calls.append((prompt, max_tokens))
        # C17-002: faithful seam -- raw output lives in the adapter raw dir.
        p = _raw_fixture(f"dsk-{id(self):x}-{len(self.calls)}", self.text)
        return {
            "status": "success",
            "execution_id": "ds-abc123",
            "raw_output_ref": str(p),
            "output_tokens": 200,
            "reasoning_tokens": self.reasoning,
            "cost": {"prompt_tokens": 60, "total_tokens": 260},
            "latency_ms": 2100,
            "error": None,
        }


def test_ds_ok_contract(tmp_path):
    """CHANGE-DETECTION: pins DeepSeek contract and token-budget policy"""
    gen = _DsFileGen(tmp_path)
    a = DeepSeekDirectAdapter(_generate=gen, usage_log=tmp_path / "u.jsonl")
    out = a.execute(_env())
    assert out["artifact_text"] == "prose artifact"
    assert out["response"]["provider"] == "deepseek"
    assert out["response"]["model"] == "deepseek-flash"
    assert out["response"]["usage"]["reasoning_tokens"] == 120
    assert out["response"]["usage"]["output_tokens"] == 200
    assert isinstance(out["elapsed_seconds"], float)
    # generous budget: CoT eats tokens, so request well above visible need
    assert gen.calls[0][1] == DEEPSEEK_MAX_OUTPUT_TOKENS >= 8192
    assert a.calls == 1


def test_ds_429_raises_no_retry(tmp_path):
    """PROPERTY: 429 raises and is never retried; failed calls never count as generation"""
    def gen(prompt, max_tokens):
        return {"status": "rate_limited", "error": {"message": "HTTP 429"},
                "cost": {}, "execution_id": "e", "raw_output_ref": "",
                "output_tokens": None, "reasoning_tokens": None,
                "latency_ms": 50}
    a = DeepSeekDirectAdapter(_generate=gen, usage_log=tmp_path / "u.jsonl")
    with pytest.raises(AdapterError, match="rate_limited"):
        a.execute(_env())
    assert a.calls == 0  # failed calls never count as generation


def test_ds_402_raises(tmp_path):
    """PROPERTY: 402 raises"""
    def gen(prompt, max_tokens):
        return {"status": "payment_required",
                "error": {"message": "HTTP 402"},
                "cost": {}, "execution_id": "e", "raw_output_ref": "",
                "output_tokens": None, "reasoning_tokens": None,
                "latency_ms": 50}
    a = DeepSeekDirectAdapter(_generate=gen, usage_log=tmp_path / "u.jsonl")
    with pytest.raises(AdapterError, match="payment_required"):
        a.execute(_env())


def test_ds_empty_visible_raises(tmp_path):
    """PROPERTY: empty visible output raises"""
    gen = _DsFileGen(tmp_path, text="   \n  ")
    a = DeepSeekDirectAdapter(_generate=gen, usage_log=tmp_path / "u.jsonl")
    with pytest.raises(AdapterError, match="empty"):
        a.execute(_env())


def test_ds_usage_log_fields(tmp_path):
    """MIXED: usage honesty and no credential material are properties; exact field values are pins"""
    log = tmp_path / "u.jsonl"
    a = DeepSeekDirectAdapter(_generate=_DsFileGen(tmp_path), usage_log=log)
    a.execute(_env(envelope_id="env-ds1", tier=3))
    rec = json.loads(log.read_text().strip())
    assert rec["provider"] == "deepseek"
    assert rec["model"] == "deepseek-flash"
    assert rec["status"] == "success"
    assert rec["reasoning_tokens"] == 120
    assert rec["output_tokens"] == 200
    assert rec["prompt_tokens"] == 60
    blob = json.dumps(rec)
    assert "sk-" not in blob and "bearer" not in blob.lower()


def test_ds_pacing_holds_interval():
    """MIXED: pacing enforced is a property; exact interval math is a pin"""
    now = [1000.0]
    slept = []

    def fake_sleep(s):
        slept.append(s)
        now[0] += s

    a = DeepSeekDirectAdapter(_generate=lambda p, m: (_ for _ in ()).throw(
        AssertionError("must not call provider in pacing test")),
        usage_log="/tmp/ds-pacing-test.jsonl",
        now_fn=lambda: now[0], sleep_fn=fake_sleep)
    a._pace()          # first call: no wait
    assert slept == []
    now[0] += 3.0      # 3s later
    a._pace()          # second call: waits the remainder
    assert len(slept) == 1
    assert abs(slept[0] - (DEEPSEEK_MIN_INTERVAL_S - 3.0)) < 1e-9


def test_ds_pacing_skips_when_due():
    """PROPERTY: no pointless wait when due"""
    now = [1000.0]
    slept = []
    a = DeepSeekDirectAdapter(
        _generate=lambda p, m: (_ for _ in ()).throw(
            AssertionError("must not call provider")),
        usage_log="/tmp/ds-pacing-test2.jsonl",
        now_fn=lambda: now[0], sleep_fn=slept.append)
    a._pace()
    now[0] += DEEPSEEK_MIN_INTERVAL_S + 1.0
    a._pace()
    assert slept == []


# ---------------------------------------------------------------------------
# HIGH 2026-10-10: raw-dir containment contract vs standalone adapters
# ---------------------------------------------------------------------------

def _repo_root():
    import live_adapters as _la
    return Path(_la.__file__).resolve().parent.parent


def test_raw_dir_matches_standalone_adapter_convention():
    # The C17-002 containment pinned adapters/raw/, but every standalone
    # adapter (gemini/nvidia/ai_router/litebox/subprocess_adapter) writes
    # Path(__file__).resolve().parent[.parent] / "raw" == compute/raw/.
    # _read_text refused every successful real-adapter call. The root must
    # be the writers' convention.
    """CHANGE-DETECTION: pins raw-dir path convention"""
    import live_adapters as _la
    repo = _repo_root()
    assert _la._raw_dir().resolve() == (repo / "raw").resolve()
    for name in ("gemini.py", "nvidia.py", "ai_router.py", "litebox.py",
                 "subprocess_adapter.py"):
        src = repo / "adapters" / name
        assert src.is_file(), f"standalone adapter missing: {name}"
        # parent.parent / "raw" covers both spellings in-tree
        # (ADAPTER_DIR.parent / "raw" and Path(__file__).parent.parent).
        convention = src.resolve().parent.parent / "raw"
        assert _la._raw_dir().resolve() == convention.resolve(), name


def test_read_text_accepts_standalone_adapter_ref():
    # Faithful replay of the defect: adapters/gemini.py writes
    # ADAPTER_DIR.parent / "raw" / "<execution_id>.txt" and sets
    # raw_output_ref to it. _read_text must read it, not refuse.
    """PROPERTY: standalone adapter refs readable; the defect regression"""
    import live_adapters as _la
    repo = _repo_root()
    gemini_py = repo / "adapters" / "gemini.py"
    raw_dir = gemini_py.resolve().parent.parent / "raw"
    raw_dir.mkdir(exist_ok=True)
    p = raw_dir / "c17t-standalone-replay.txt"
    p.write_text("real adapter output")
    _RAW_FIXTURES.append(p)
    assert _la._read_text({"raw_output_ref": str(p)}) == "real adapter output"


def test_read_text_still_refuses_outside_raw_dir(tmp_path):
    # C17-002 containment survives the move: a ref outside compute/raw/
    # is still a named AdapterError, never a silent "".
    """PROPERTY: containment; outside refs refused"""
    import live_adapters as _la
    from live_adapters import _read_text, AdapterError
    outside = tmp_path / "evil.txt"
    outside.write_text("x")
    with pytest.raises(AdapterError, match="outside the adapter raw dir"):
        _read_text({"raw_output_ref": str(outside)})
    assert _la._raw_dir().resolve() != tmp_path.resolve()


def test_read_refused_still_logs_usage(tmp_path):
    # Sibling of the 2026-10-10 usage-log defect (found in the same
    # investigation): when _read_text refuses the raw ref, the provider
    # call already happened — the usage log must keep its one-line-per-
    # call promise (status "read_refused"), never silently understate.
    """PROPERTY: refused reads still logged; one-line-per-call promise"""
    from live_adapters import DeepSeekDirectAdapter, AdapterError
    import json as _json
    log = tmp_path / "usage.jsonl"

    def _evil_generate(prompt, max_tokens):
        return {"status": "success", "execution_id": "ds-evil1",
                "raw_output_ref": "/etc/hostname",
                "output_tokens": 5, "cost": {}, "latency_ms": 1,
                "error": None}

    a = DeepSeekDirectAdapter(_generate=_evil_generate,
                              usage_log=str(log))
    with pytest.raises(AdapterError, match="outside the adapter raw dir"):
        a.execute(_env())
    lines = [ _json.loads(l) for l in log.read_text().splitlines()
              if l.strip() ]
    assert len(lines) == 1
    assert lines[0]["status"] == "read_refused"
    assert lines[0]["execution_id"] == "ds-evil1"


# ---------------------------------------------------------------------------
# LOW J-017 (2026-10-10): raw-dir retention. The adapter raw dir grew
# unbounded (11MB / 2732 files, no policy). Oldest-first pruning on write.
# ---------------------------------------------------------------------------

import os as _os  # noqa: E402

from live_adapters import _prune_raw_dir  # noqa: E402


def _seed_raw(d, n, size=100, mtime_step=10):
    base = 1_700_000_000
    for i in range(n):
        p = d / f"exec-{i:04d}.txt"
        p.write_text("x" * size)
        _os.utime(p, (base + i * mtime_step, base + i * mtime_step))


def test_prune_raw_dir_enforces_file_cap(tmp_path, monkeypatch):
    """PROPERTY: oldest-first pruning enforces the file cap"""
    import live_adapters
    d = tmp_path / "raw"
    d.mkdir()
    _seed_raw(d, 10)
    monkeypatch.setattr(live_adapters, "RAW_DIR_MAX_FILES", 5)
    removed = _prune_raw_dir(d)
    assert removed == 5
    remaining = sorted(p.name for p in d.iterdir())
    # Oldest-first: the 5 newest survive.
    assert remaining == [f"exec-{i:04d}.txt" for i in range(5, 10)]


def test_prune_raw_dir_enforces_byte_cap(tmp_path, monkeypatch):
    """PROPERTY: oldest-first pruning enforces the byte cap"""
    import live_adapters
    d = tmp_path / "raw"
    d.mkdir()
    _seed_raw(d, 4, size=1000)
    monkeypatch.setattr(live_adapters, "RAW_DIR_MAX_BYTES", 2500)
    removed = _prune_raw_dir(d)
    assert removed == 2
    total = sum(p.stat().st_size for p in d.iterdir())
    assert total <= 2500


def test_prune_raw_dir_noop_under_caps(tmp_path):
    """PROPERTY: under caps nothing pruned"""
    d = tmp_path / "raw"
    d.mkdir()
    _seed_raw(d, 3)
    assert _prune_raw_dir(d) == 0
    assert len(list(d.iterdir())) == 3


def test_prune_raw_dir_missing_dir_is_noop(tmp_path):
    """CHANGE-DETECTION: pins missing-dir edge"""
    assert _prune_raw_dir(tmp_path / "nope") == 0


# ---------------------------------------------------------------------------
# MEDIUM track-c (2026-10-10): tier-1 prompt instructs integration, not
# generation. T1 re-generated whole apps from the objective instead of
# composing from evidence; now the output requirement is tier-specific.
# ---------------------------------------------------------------------------

def test_t1_prompt_instructs_integration():
    """MIXED: integration instruction is the fix; exact strings are pins"""
    p = _build_prompt(_env(tier=1, kit_ref="kit-1",
                           context_scope={"item": {"goal_n": 1},
                                          "t3_artifact_texts": {"u1": "evidence text"}}))
    assert "tier-1 integration" in p
    assert "ONLY from the t3_artifact_texts evidence" in p
    assert "UNVERIFIED" in p
    assert "Do NOT generate new content" in p


def test_t3_prompt_keeps_generic_requirement():
    """MIXED: generic requirement kept is a regression property; exact strings are pins"""
    p = _build_prompt(_env(tier=3))
    assert "tier-1 integration" not in p
    assert "Stay within the assignment above" in p


def test_t1_prompt_carries_evidence():
    """PROPERTY: evidence carried into the prompt"""
    p = _build_prompt(_env(tier=1, kit_ref="kit-1",
                           context_scope={"item": {"goal_n": 1},
                                          "t3_artifact_texts": {"u1": "evidence text"}}))
    assert "evidence text" in p
