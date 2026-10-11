"""Track E batch8-cycle24: unrecorded config alongside the code ref.

- LOW wave11 code-ref env gaps: PIPELINE_MODE and
  PIPELINE_CANARY_SCOPE change security properties without changing
  bytes. Recorded alongside the hash, not hashed.
- LOW wave11 rpm-state invisibility: adapters/gemini_rpm_state.json
  gates provider calls but was invisible on all three axes.
  Its content hash is now recorded (state, not code -- never mixed
  into tree_sha256).
"""
import hashlib
import json
import subprocess
from pathlib import Path

import pytest

from driver import _pipeline_code_ref


def _fake_tree(tmp_path):
    cdir = tmp_path / "compute"
    pdir = cdir / "pipeline"
    pdir.mkdir(parents=True)
    (pdir / "a.py").write_text("x = 1\n", encoding="utf-8")
    return cdir, pdir


def test_c24_mode_and_scope_recorded(tmp_path, monkeypatch):
    """CHANGE-DETECTION: pins mode and scope recording"""
    cdir, pdir = _fake_tree(tmp_path)
    monkeypatch.setenv("PIPELINE_MODE", "enforced")
    monkeypatch.setenv("PIPELINE_CANARY_SCOPE", "track-e")
    ref = _pipeline_code_ref(pdir)
    assert ref["pipeline_mode"] == "enforced"
    assert ref["canary_scope"] == "track-e"


def test_c24_mode_absent_is_none(tmp_path, monkeypatch):
    """CHANGE-DETECTION: pins absent-is-none"""
    cdir, pdir = _fake_tree(tmp_path)
    monkeypatch.delenv("PIPELINE_MODE", raising=False)
    monkeypatch.delenv("PIPELINE_CANARY_SCOPE", raising=False)
    ref = _pipeline_code_ref(pdir)
    assert ref["pipeline_mode"] is None
    assert ref["canary_scope"] is None


def test_c24_rpm_state_recorded(tmp_path):
    """MIXED: state recorded never hashed is a property; the exact key is a pin"""
    cdir, pdir = _fake_tree(tmp_path)
    adir = cdir / "adapters"
    adir.mkdir()
    payload = b'{"tokens": 3, "reset": 123}'
    (adir / "gemini_rpm_state.json").write_bytes(payload)
    ref = _pipeline_code_ref(pdir)
    assert ref["gemini_rpm_state_sha256_at_start"] == hashlib.sha256(payload).hexdigest()
    # State is recorded, never mixed into the code hash.
    (adir / "gemini_rpm_state.json").write_bytes(b'{"tokens": 0}')
    ref2 = _pipeline_code_ref(pdir)
    assert ref2["tree_sha256"] == ref["tree_sha256"]
    assert ref2["gemini_rpm_state_sha256_at_start"] != ref["gemini_rpm_state_sha256_at_start"]


def test_c24_rpm_state_absent_is_none(tmp_path):
    """CHANGE-DETECTION: pins absent-is-none"""
    cdir, pdir = _fake_tree(tmp_path)
    ref = _pipeline_code_ref(pdir)
    assert ref["gemini_rpm_state_sha256_at_start"] is None
