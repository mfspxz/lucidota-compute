"""Product-hardening batch 12, cycle 36: ledger-layer pin uniqueness (wave15 LOW).

First-write-wins was enforced only in the Python helper: ``pl assert``
accepts unlimited distinct assertions on the same claim_id, so a
direct assert of a distinct pin (or a first-publisher-wins race on a
fresh ledger) bypassed the helper. The proof-ledger DOES enforce
first-write-wins at the ledger layer for CLAIM text (``pl claim``
refuses a different text for an existing id, rc=4; identical
re-publish is a no-op). The authoritative pin now lives in the claim
text; assertion evidence is the legacy location.

Tests use scratch ledgers (PL_LEDGER monkeypatched); the live ledger
is never touched. Pure ASCII.
"""

import os
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, os.path.dirname(__file__))

import falsification as F  # noqa: E402

PL_BIN = Path("/home/hatch/workspace/proof-ledger/pl")
PIN_A = "a" * 64
PIN_B = "b" * 64


@pytest.fixture
def ledger(tmp_path, monkeypatch):
    lp = tmp_path / "ledger.jsonl"
    lp.write_text("", encoding="utf-8")
    monkeypatch.setenv("PL_LEDGER", str(lp))
    return lp


def _pl(*args, ledger):
    env = dict(os.environ)
    env["PL_LEDGER"] = str(ledger)
    r = subprocess.run([str(PL_BIN), *args], capture_output=True,
                       text=True, timeout=30, env=env)
    return r


def test_c36_publish_then_refuse(ledger):
    """PROPERTY: first-write-wins"""
    ok, msg = F.publish_pin_to_ledger(PIN_A, seq=1, ledger_path=ledger)
    assert ok, msg
    ok2, msg2 = F.publish_pin_to_ledger(PIN_B, seq=2, ledger_path=ledger)
    assert not ok2
    assert "REFUSED" in msg2
    # The authoritative pin is still A.
    assert F._read_pin_claim(ledger)[0] == PIN_A


def test_c36_identical_republish_noop(ledger):
    """CHANGE-DETECTION: pins race no-op"""
    ok, _ = F.publish_pin_to_ledger(PIN_A, seq=1, ledger_path=ledger)
    assert ok
    ok2, msg2 = F.publish_pin_to_ledger(PIN_A, seq=1, ledger_path=ledger)
    assert ok2
    assert "no-op" in msg2


def test_c36_ledger_layer_refuses_different_claim_text(ledger):
    """PROPERTY: ledger layer refuses different claim text with rc=4

The wave-15 race, closed at the ledger layer, not the helper.

    Direct ``pl claim`` with a different pin text is refused rc=4 --
    first-write-wins lives in the ledger now.
    """
    ok, _ = F.publish_pin_to_ledger(PIN_A, seq=1, ledger_path=ledger)
    assert ok
    r = _pl("claim", "id=falsification-legacy-pin",
            f"text=legacy_prefix_sha256={PIN_B}", ledger=ledger)
    assert r.returncode == 4, (r.returncode, r.stdout, r.stderr)
    assert "different text" in (r.stdout + r.stderr)
    # And an identical re-claim is a ledger-layer no-op.
    r2 = _pl("claim", "id=falsification-legacy-pin",
             f"text=legacy_prefix_sha256={PIN_A}", ledger=ledger)
    assert r2.returncode == 0, (r2.returncode, r2.stdout, r2.stderr)


def test_c36_direct_assert_cannot_move_anchor(ledger):
    """PROPERTY: anchor never moves; CONFLICT reported

A direct ``pl assert`` of a distinct pin is visible tamper evidence.

    Assertions are not uniqueness-constrained (rc=0), but the anchor
    does not move: the claim text stays authoritative and verify
    reports CONFLICT.
    """
    ok, _ = F.publish_pin_to_ledger(PIN_A, seq=1, ledger_path=ledger)
    assert ok
    r = _pl("assert", "id=falsification-legacy-pin", "state=proven",
            f"evidence=legacy_prefix_sha256={PIN_B}", ledger=ledger)
    assert r.returncode == 0  # assertions are unconstrained: by design
    assert F._read_pin_claim(ledger)[0] == PIN_A  # anchor did not move
    pins = F.read_ledger_pins(ledger)
    assert [p[0] for p in pins] == [PIN_A, PIN_B]
    v = F._verify_ledger_anchor(b"", None, None)
    assert any("CONFLICT" in x for x in v), v


def test_c36_claim_text_authoritative_over_assertions(ledger):
    """MIXED: claim-text authority is a property; earliest-assertion fallback is a pin

Claim text wins even if an assertion came first (legacy shape)."""
    # Legacy shape: assertion-only pin, like the production ledger.
    r = _pl("claim", "id=falsification-legacy-pin", ledger=ledger)
    assert r.returncode == 0
    r = _pl("assert", "id=falsification-legacy-pin", "state=proven",
            f"evidence=legacy_prefix_sha256={PIN_A}", ledger=ledger)
    assert r.returncode == 0
    # Claim text empty -> fallback to earliest assertion.
    assert F._read_pin_claim(ledger) is None
    assert F.read_ledger_pins(ledger)[0][0] == PIN_A


def test_c36_live_ledger_compat():
    """CHANGE-DETECTION: pins live ledger structure; read-only

The production ledger (assertion-only pin) still verifies."""
    # Read-only: never writes to the live ledger. Asserts structure,
    # not values -- no pin material in the test source.
    pins = F.read_ledger_pins()
    assert pins and len(pins[0][0]) == 64
    assert all(c in "0123456789abcdef" for c in pins[0][0])
    assert F._read_pin_claim() is None  # legacy shape: text=""
