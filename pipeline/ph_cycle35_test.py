"""Product-hardening batch 12, cycle 35: anchor applicability (wave15 LOW) +
branch-ref top-level label (wave15 LOW).

- LOW verifier-location dependence: _ledger_applies_to compared the
  log path against DEFAULT_PATH, which is __file__-derived -- a copy
  of falsification.py in /tmp silently skipped the ledger anchor when
  verifying the production log. The anchor decision now keys on the
  LOG's canonical identity (home-relative production path,
  independent of verifier location). Any skip is LOUD: stderr warning
  + anchor_report entry, never silent.
- LOW branch-ref label: identity_basis "git" sounded strong for a
  mutable branch name. Branch refs now get top-level "git-branch".

Zero provider calls. Pure ASCII.
"""

import importlib.util
import os
import shutil
import sys
import tempfile
from pathlib import Path

import pytest

sys.path.insert(0, os.path.dirname(__file__))

import falsification  # noqa: E402


@pytest.fixture
def no_pl_ledger(monkeypatch):
    monkeypatch.delenv("PL_LEDGER", raising=False)


def test_c35_canonical_identity_matches_production(no_pl_ledger):
    """CHANGE-DETECTION: pins layout

In this layout the canonical log IS the installed default."""
    assert (falsification._canonical_production_log().resolve()
            == falsification.DEFAULT_PATH.resolve())


def test_c35_copied_module_still_applies_anchor(no_pl_ledger, tmp_path):
    """PROPERTY: verifier-location independence

Wave-15 replay: a copied falsification.py must not skip the anchor.

    The old code derived DEFAULT_PATH from __file__, so a copy in
    /tmp computed a different default and _ledger_applies_to() went
    False on the production log -- silently. The canonical identity
    does not depend on verifier location.
    """
    dst = tmp_path / "falsification.py"
    shutil.copy(falsification.__file__, dst)
    spec = importlib.util.spec_from_file_location("falsification_copy",
                                                  dst)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    prod = str(falsification._canonical_production_log())
    assert mod._ledger_applies_to(prod) is True
    assert (mod._canonical_production_log().resolve()
            == falsification._canonical_production_log().resolve())


def test_c35_scratch_log_skip_is_loud(no_pl_ledger, tmp_path, capsys):
    """PROPERTY: skip is loud, never silent; report text is vocabulary

A non-applicable log skips loudly, never silently."""
    log = tmp_path / "scratch.jsonl"
    log.write_text("", encoding="utf-8")
    report = []
    violations = falsification.verify(log, anchor_report=report)
    assert violations == []
    assert len(report) == 1
    assert "not applicable" in report[0]
    assert "GENESIS anchor only" in report[0]
    err = capsys.readouterr().err
    assert "warning: falsification.verify" in err
    assert "not applicable" in err


def test_c35_explicit_pl_ledger_applies(tmp_path, monkeypatch):
    """PROPERTY: explicit operator intent applies

Explicit operator intent (PL_LEDGER) applies to any log path."""
    lp = tmp_path / "ledger.jsonl"
    lp.write_text("", encoding="utf-8")
    monkeypatch.setenv("PL_LEDGER", str(lp))
    assert falsification._ledger_applies_to(
        tmp_path / "anything.jsonl") is True


def test_c35_pl_bin_resolves():
    """CHANGE-DETECTION: pins environment

The pl binary is found via module path or canonical fallback."""
    assert falsification._pl_bin().exists()


def test_c35_production_log_applies_without_pl_ledger(no_pl_ledger):
    """PROPERTY: canonical production log applies the anchor by default

The canonical production log applies the anchor with no env."""
    assert falsification._ledger_applies_to(
        falsification._canonical_production_log()) is True
    # A sibling scratch path does not.
    sib = (falsification._canonical_production_log().parent
           / "scratch.jsonl")
    assert falsification._ledger_applies_to(sib) is False
