"""Adoption sprint 2026-10-10: check severities + artifact cache.

Severity model: additive on CheckResult, default "fail" preserves the
historical dead-letter behavior. Cache: content-addressed, advisory,
corrupt entries are misses.
"""

import pytest

from checks import CheckResult, SEVERITIES
from artifact_cache import cache_key, lookup, store, invalidate


def _cr(passed, severity="fail"):
    return CheckResult(
        task_id="u1", tier=3, op="t3-completion", passed=passed,
        evidence_refs=["abc123"], severity=severity,
    )


def test_severity_default_is_fail():
    """CHANGE-DETECTION: pins the default severity (historical behavior)."""
    cr = CheckResult(task_id="u1", tier=3, op="t3-completion",
                     passed=False, evidence_refs=["abc123"])
    assert cr.severity == "fail"
    assert cr.gate_action() == "fail"


def test_severity_vocab_rejects_unknown():
    """PROPERTY: unknown severities are rejected, never silently accepted."""
    with pytest.raises(ValueError):
        CheckResult(task_id="u1", tier=3, op="t3-completion",
                    passed=False, evidence_refs=["abc123"],
                    severity="explode")


def test_gate_action_matrix():
    """PROPERTY: the severity -> gate-action decision table."""
    assert _cr(True).gate_action() == "pass"
    assert _cr(True, "warn").gate_action() == "pass"  # severity ignored on pass
    assert _cr(False, "fail").gate_action() == "fail"
    assert _cr(False, "warn").gate_action() == "warn"
    assert _cr(None).gate_action() == "unknown"


def test_severity_round_trip():
    """CHANGE-DETECTION: pins severity serialization round-trip."""
    cr = _cr(False, "warn")
    d = cr.to_dict()
    assert d["severity"] == "warn"
    assert CheckResult.from_dict(d) == cr


def test_severity_compat_old_dict():
    """CHANGE-DETECTION: pins backward compat with pre-severity dicts."""
    d = _cr(False).to_dict()
    del d["severity"]
    assert CheckResult.from_dict(d).severity == "fail"


def test_cache_key_stable_and_sensitive():
    """MIXED: the key is sensitive to every input (PROPERTY); 64-hex
    digest pins the hash choice (CHANGE-DETECTION)."""
    k1 = cache_key("goal text", "a/b.py", "treedigest1")
    assert cache_key("goal text", "a/b.py", "treedigest1") == k1
    assert cache_key("goal text!", "a/b.py", "treedigest1") != k1
    assert cache_key("goal text", "a/b.py", "treedigest2") != k1
    assert len(k1) == 64


def test_cache_store_lookup_roundtrip(tmp_path):
    """CHANGE-DETECTION: pins store/lookup round-trip behavior."""
    key = cache_key("g", "a.py", "t")
    assert lookup(key, base=tmp_path) is None  # miss before store
    store(key, b"artifact bytes", base=tmp_path)
    assert lookup(key, base=tmp_path) == b"artifact bytes"


def test_cache_corrupt_entry_is_miss(tmp_path):
    """PROPERTY: a corrupted cache entry is never served."""
    key = cache_key("g", "a.py", "t")
    p = store(key, b"good bytes", base=tmp_path)
    p.write_bytes(b"tampered")  # corrupt the artifact file
    assert lookup(key, base=tmp_path) is None


def test_cache_key_mismatch_is_miss(tmp_path):
    """PROPERTY: a non-matching key never hits."""
    key = cache_key("g", "a.py", "t")
    store(key, b"bytes", base=tmp_path)
    assert lookup(cache_key("other", "a.py", "t"), base=tmp_path) is None


def test_cache_invalidate(tmp_path):
    """CHANGE-DETECTION: pins invalidate semantics."""
    key = cache_key("g", "a.py", "t")
    store(key, b"bytes", base=tmp_path)
    assert invalidate(key, base=tmp_path) is True
    assert lookup(key, base=tmp_path) is None
    assert invalidate(key, base=tmp_path) is False
