"""PIPE-001 tests: prompts registry (distribute, never author).

Zero provider calls. Local-only.
"""

import hashlib
import json
import re

import pytest

import prompts
from prompts import (
    DEFAULT_PROMPT_ID,
    DEFAULT_PROMPT_TEXT,
    DEFAULT_PROMPT_VERSION,
    MAX_PROMPT_CHARS,
    PROMPTS_VERSION,
    Prompt,
    PromptRegistry,
    get,
    get_prompt,
    pin,
    prompt_ids,
    register,
    verify_disk_index,
    versions,
)


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


# ---------------------------------------------------------------- register/get

def test_register_get_roundtrip_byte_identical():
    reg = PromptRegistry()
    text = "Objective: ship it.\n\nDevelopment rules:\n- Keep it deterministic.\n\nTëxt wïth ünïcode ✓"
    reg.register("dev-rules", "1", text, _sha(text))
    assert reg.get("dev-rules", "1") == text
    assert reg.get("dev-rules", "1").encode("utf-8") == text.encode("utf-8")


def test_re_register_same_text_is_idempotent():
    reg = PromptRegistry()
    text = "stable text"
    first = reg.register("idem", "2", text, _sha(text))
    second = reg.register("idem", "2", text, _sha(text))
    assert first is second
    assert reg.get("idem", "2") == text


def test_re_register_same_id_version_different_text_rejected():
    reg = PromptRegistry()
    reg.register("locked", "1", "original", _sha("original"))
    with pytest.raises(ValueError, match="[Ii]mmutable"):
        reg.register("locked", "1", "modified", _sha("modified"))
    # Original text survives the attempt.
    assert reg.get("locked", "1") == "original"


def test_sha256_mismatch_rejected_fail_closed():
    reg = PromptRegistry()
    with pytest.raises(ValueError, match="sha256 mismatch"):
        reg.register("spoof", "1", "real text", _sha("different text"))
    with pytest.raises(KeyError):
        reg.get("spoof", "1")


def test_same_text_different_version_allowed():
    reg = PromptRegistry()
    reg.register("evolve", "1", "v1 text", _sha("v1 text"))
    reg.register("evolve", "2", "v1 text", _sha("v1 text"))
    assert reg.pin("evolve") == ("2", _sha("v1 text"))


def test_pin_resolves_latest_numeric_not_lexical():
    # CHANGE-DETECTION: pins numeric-not-lexical resolution; update freely on behavior change; never cite as proof
    reg = PromptRegistry()
    for v in ("1", "2", "9", "10", "1.2"):
        reg.register("num", v, f"text {v}", _sha(f"text {v}"))
    version, sha = reg.pin("num")
    assert version == "10"
    assert sha == _sha("text 10")


def test_get_unknown_is_plain_error():
    reg = PromptRegistry()
    with pytest.raises(KeyError, match="register it first"):
        reg.get("nope", "1")
    with pytest.raises(KeyError, match="register it first"):
        reg.pin("nope")


def test_malformed_inputs_rejected():
    reg = PromptRegistry()
    with pytest.raises(ValueError):
        reg.register("", "1", "t", _sha("t"))
    with pytest.raises(ValueError):
        reg.register("ok", "v1", "t", _sha("t"))  # non-numeric version
    with pytest.raises(ValueError):
        reg.register("ok", "1", "t", "not-a-sha")
    with pytest.raises(ValueError):
        reg.register("ok", "1", "", _sha(""))
    with pytest.raises(ValueError):
        reg.register("ok", "1", "x" * (MAX_PROMPT_CHARS + 1),
                     _sha("x" * (MAX_PROMPT_CHARS + 1)))


def test_get_returns_str_immutable():
    reg = PromptRegistry()
    reg.register("imm", "1", "frozen", _sha("frozen"))
    got = reg.get("imm", "1")
    assert isinstance(got, str)
    prompt = reg.get_prompt("imm", "1")
    assert isinstance(prompt, Prompt)
    with pytest.raises(Exception):
        prompt.text = "mutated"  # frozen dataclass
    assert reg.get("imm", "1") == "frozen"


def test_prompt_ids_and_versions_deterministic():
    # CHANGE-DETECTION: pins sorted ordering; update freely on behavior change; never cite as proof
    reg = PromptRegistry()
    reg.register("b-id", "1", "b", _sha("b"))
    reg.register("a-id", "2", "a2", _sha("a2"))
    reg.register("a-id", "1", "a1", _sha("a1"))
    assert reg.prompt_ids() == ["a-id", "b-id"]
    assert reg.versions("a-id") == ["1", "2"]


def test_registry_instances_are_isolated():
    a, b = PromptRegistry(), PromptRegistry()
    a.register("only-a", "1", "x", _sha("x"))
    with pytest.raises(KeyError):
        b.get("only-a", "1")


# ---------------------------------------------------------------- default prompt

def test_default_prompt_seeded_and_pinned():
    # CHANGE-DETECTION: pins shipped default prompt content; update freely on behavior change; never cite as proof
    assert PROMPTS_VERSION == "prompts/1"
    assert DEFAULT_PROMPT_ID in prompt_ids()
    version, sha = pin(DEFAULT_PROMPT_ID)
    assert version == DEFAULT_PROMPT_VERSION
    text = get(DEFAULT_PROMPT_ID, version)
    assert text == DEFAULT_PROMPT_TEXT
    assert _sha(text) == sha


def test_default_prompt_is_marked_placeholder():
    # CHANGE-DETECTION: pins placeholder wording; update freely on behavior change; never cite as proof
    text = get(DEFAULT_PROMPT_ID, DEFAULT_PROMPT_VERSION)
    lowered = text.lower()
    assert "placeholder" in lowered
    assert "developer-supplied" in lowered or "developer supplied" in lowered
    # The four §13 example-work-order development rules, verbatim.
    for rule in (
        "Preserve existing work.",
        "Reuse the existing stack.",
        "Keep deterministic logic deterministic.",
        "Do not exceed assigned resource limits.",
    ):
        assert rule in text


def test_default_prompt_re_register_different_text_rejected():
    with pytest.raises(ValueError, match="[Ii]mmutable"):
        register(DEFAULT_PROMPT_ID, DEFAULT_PROMPT_VERSION,
                 "hijacked", _sha("hijacked"))
    assert get(DEFAULT_PROMPT_ID, DEFAULT_PROMPT_VERSION) == DEFAULT_PROMPT_TEXT


# ---------------------------------------------------------------- disk index

def test_verify_disk_index_clean_on_shipped_index(tmp_path):
    # CHANGE-DETECTION: pins shipped index state; update freely on behavior change; never cite as proof
    import pathlib
    shipped = pathlib.Path(__file__).resolve().parent.parent / "pipeline-prompts" / "INDEX.json"
    assert shipped.is_file(), "pipeline-prompts/INDEX.json missing"
    errors = verify_disk_index(shipped)
    assert errors == [], errors


def test_verify_disk_index_detects_tampered_file(tmp_path):
    reg = PromptRegistry()
    text = "audited text"
    reg.register("audit", "1", text, _sha(text))
    entry = tmp_path / "audit" / "1.txt"
    entry.parent.mkdir()
    entry.write_bytes(b"tampered bytes")
    index = {
        "prompts_version": PROMPTS_VERSION,
        "entries": {"audit": {"1": {"sha256": _sha(text), "path": "audit/1.txt"}}},
    }
    index_path = tmp_path / "INDEX.json"
    index_path.write_text(json.dumps(index))
    errors = reg.verify_disk_index(index_path)
    assert errors, "tampered file must be detected"
    assert any("sha256" in e for e in errors)


def test_verify_disk_index_detects_unregistered_entry(tmp_path):
    reg = PromptRegistry()
    entry = tmp_path / "ghost" / "1.txt"
    entry.parent.mkdir()
    entry.write_bytes(b"ghost text")
    index = {
        "prompts_version": PROMPTS_VERSION,
        "entries": {"ghost": {"1": {"sha256": _sha("ghost text"), "path": "ghost/1.txt"}}},
    }
    index_path = tmp_path / "INDEX.json"
    index_path.write_text(json.dumps(index))
    errors = reg.verify_disk_index(index_path)
    assert any("not registered" in e for e in errors)


def test_disk_file_bytes_identical_to_registry():
    # CHANGE-DETECTION: pins disk/registry consistency; update freely on behavior change; never cite as proof
    import pathlib
    p = (pathlib.Path(__file__).resolve().parent.parent
         / "pipeline-prompts" / DEFAULT_PROMPT_ID
         / (DEFAULT_PROMPT_VERSION + ".txt"))
    assert p.read_bytes() == DEFAULT_PROMPT_TEXT.encode("utf-8")


# ---------------------------------------------------------------- static check

def test_no_model_call_imports():
    import pathlib
    src = pathlib.Path(__file__).with_name("prompts.py").read_text()
    lowered = src.lower()
    providers = ["openai", "anthropic", "generativeai", "vertexai", "nvidia",
                 "deepseek", "mistral", "openrouter", "litellm", "langchain",
                 "transformers", "huggingface", "groq", "together", "cohere",
                 "replicate", "ollama", "bedrock"]
    hits = [p for p in providers
            if re.search(r"\b" + re.escape(p) + r"\b", lowered)]
    assert not hits, f"model-call references in module: {hits}"
    assert "import requests" not in lowered  # no network calls at all
    # No code path generates prompt content: no templating of prompt text.
    assert "def generate" not in lowered
    assert "def compose" not in lowered
