"""Tests for pipeline/falsification.py (HIGH J-020 2026-10-10).

The falsification log was forgeable: no chain, no readers. These tests pin
the tamper-evidence: append chains, verify passes, and both demonstrated
forgeries (altered entry, altered legacy prefix) are detected.

HIGH GENESIS-forgery (2026-10-10): the v1 witness published only the
chain head, so a forged legacy prefix + re-chain via the module verified
clean. The witness now pins legacy_prefix_sha256; these tests replay the
red-team forgery and require verify() to catch it.

Hygiene: every test uses a tmp witness path. Earlier revisions wrote to
the production witness as a side effect (clobbering the live chain-head
record); the module now accepts witness_path everywhere and the CLI
accepts --witness.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import falsification


def _tmp_log(tmp_path):
    return tmp_path / "falsification.jsonl"


def _tmp_witness(tmp_path):
    return tmp_path / "falsification.witness.json"


def _append(p, wp, fields):
    return falsification.append(p, fields, witness_path=wp)


def _verify(p, wp):
    return falsification.verify(p, witness_path=wp)


def _witness(wp):
    return json.loads(wp.read_text(encoding="utf-8"))


def test_append_chains_and_verify_clean(tmp_path):
    """MIXED: chain linkage is a property; exact seq numbers are pins"""
    p, wp = _tmp_log(tmp_path), _tmp_witness(tmp_path)
    p.write_text("", encoding="utf-8")
    e1 = _append(p, wp, {"claim_id": "T1", "severity": "HIGH"})
    e2 = _append(p, wp, {"claim_id": "T2", "severity": "LOW"})
    assert e2["prev_hash"] == e1["entry_hash"]
    assert e1["seq"] == 1 and e2["seq"] == 2
    assert _verify(p, wp) == []


def test_tampered_entry_detected(tmp_path):
    """PROPERTY: in-place edit detected"""
    p, wp = _tmp_log(tmp_path), _tmp_witness(tmp_path)
    p.write_text("", encoding="utf-8")
    _append(p, wp, {"claim_id": "T1", "severity": "HIGH"})
    _append(p, wp, {"claim_id": "T2", "severity": "LOW"})
    lines = p.read_text(encoding="utf-8").split("\n")
    obj = json.loads(lines[0])
    obj["entry"]["severity"] = "LOW"  # in-place severity edit (J-020 demo)
    lines[0] = json.dumps(obj, sort_keys=True)
    p.write_text("\n".join(lines), encoding="utf-8")
    violations = _verify(p, wp)
    assert any("line 1" in v and "entry_hash mismatch" in v for v in violations), violations
    # The break is also visible downstream (link after the tamper).
    assert len(violations) >= 1


def test_forged_backdated_entry_detected(tmp_path):
    """PROPERTY: forged raw append detected"""
    p, wp = _tmp_log(tmp_path), _tmp_witness(tmp_path)
    p.write_text("", encoding="utf-8")
    _append(p, wp, {"claim_id": "REAL-1", "severity": "HIGH"})
    # Forged raw append (bypassing the module), mimicking the J-020 demo.
    with open(p, "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"claim_id": "FORGE-1", "severity": "LOW",
                             "recorded_at": "2026-01-01"}) + "\n")
    violations = _verify(p, wp)
    assert any("line 2" in v and "unchained entry after chained" in v
               for v in violations), violations


def test_legacy_prefix_anchored(tmp_path):
    """PROPERTY: legacy tamper breaks the anchor"""
    p, wp = _tmp_log(tmp_path), _tmp_witness(tmp_path)
    # Two legacy (pre-chain) lines, then chained appends.
    p.write_text('{"claim_id": "LEGACY-1"}\n{"claim_id": "LEGACY-2"}\n',
                 encoding="utf-8")
    e = _append(p, wp, {"claim_id": "NEW-1"})
    assert e["prev_hash"].startswith("GENESIS:")
    assert _verify(p, wp) == []
    # Tamper a legacy line: the anchor must break.
    text = p.read_text(encoding="utf-8").replace("LEGACY-1", "LEGACY-X")
    p.write_text(text, encoding="utf-8")
    violations = _verify(p, wp)
    assert any("legacy anchor mismatch" in v for v in violations), violations


def test_reordered_entries_detected(tmp_path):
    """PROPERTY: reorder detected"""
    p, wp = _tmp_log(tmp_path), _tmp_witness(tmp_path)
    p.write_text("", encoding="utf-8")
    _append(p, wp, {"claim_id": "A"})
    _append(p, wp, {"claim_id": "B"})
    _append(p, wp, {"claim_id": "C"})
    lines = [ln for ln in p.read_text(encoding="utf-8").split("\n") if ln.strip()]
    lines[1], lines[2] = lines[2], lines[1]
    p.write_text("\n".join(lines) + "\n", encoding="utf-8")
    violations = _verify(p, wp)
    assert any("prev_hash mismatch" in v for v in violations), violations


def test_append_rejects_non_json_fields(tmp_path):
    """PROPERTY: non-JSON fields rejected fail-closed"""
    p, wp = _tmp_log(tmp_path), _tmp_witness(tmp_path)
    p.write_text("", encoding="utf-8")
    try:
        _append(p, wp, {"bad": object()})
    except ValueError:
        return
    raise AssertionError("non-JSON fields must be rejected")


def test_cli_verify_roundtrip(tmp_path, capsys):
    """CHANGE-DETECTION: pins CLI verify output"""
    p, wp = _tmp_log(tmp_path), _tmp_witness(tmp_path)
    p.write_text("", encoding="utf-8")
    _append(p, wp, {"claim_id": "CLI-1"})
    assert falsification.main(["verify", "--path", str(p),
                               "--witness", str(wp)]) == 0
    out = capsys.readouterr().out
    assert "chain OK" in out


# ---------------------------------------------------------------------------
# HIGH GENESIS-forgery (2026-10-10): legacy-prefix pinning
# ---------------------------------------------------------------------------

def _legacy_log_with_pin(tmp_path):
    """Two legacy lines + two chained appends; returns (log, witness)."""
    p, wp = _tmp_log(tmp_path), _tmp_witness(tmp_path)
    p.write_text('{"claim_id": "LEGACY-1"}\n{"claim_id": "LEGACY-2"}\n',
                 encoding="utf-8")
    _append(p, wp, {"claim_id": "REAL-1", "severity": "HIGH"})
    _append(p, wp, {"claim_id": "REAL-2", "severity": "MEDIUM"})
    return p, wp


def test_pin_published_and_carried_forward(tmp_path):
    """MIXED: pin carried forward never recomputed is a property; schema, hex, and seq are pins"""
    p, wp = _legacy_log_with_pin(tmp_path)
    w = _witness(wp)
    assert w["schema"] == "falsification-witness/2"
    pin = w.get("legacy_prefix_sha256")
    assert isinstance(pin, str) and len(pin) == 64, w
    # A second append carries the SAME pin forward (never recomputes).
    _append(p, wp, {"claim_id": "REAL-3"})
    w2 = _witness(wp)
    assert w2["legacy_prefix_sha256"] == pin
    assert w2["seq"] == 5  # 2 legacy lines + 3 chained appends
    assert _verify(p, wp) == []


def test_pin_matches_genesis_anchor(tmp_path):
    """CHANGE-DETECTION: pins GENESIS anchor wire format"""
    p, wp = _legacy_log_with_pin(tmp_path)
    lines = [ln for ln in p.read_text(encoding="utf-8").split("\n")
             if ln.strip()]
    first_chained = json.loads(lines[2])
    assert first_chained["prev_hash"] == \
        "GENESIS:" + _witness(wp)["legacy_prefix_sha256"]


def test_genesis_forgery_replay_detected(tmp_path):
    """PROPERTY: wave-9 forgery replay caught

Wave-9 replay: forged legacy entries + re-chain via the module.

    The attacker copies the log, inserts forged "legacy-format" lines
    into the pre-chain prefix, and re-chains through append(). The v1
    witness verified this clean; the pin must catch it.
    """
    p, wp = _legacy_log_with_pin(tmp_path)
    pin = _witness(wp)["legacy_prefix_sha256"]
    # Attacker's scratch copy: forge 3 legacy-format entries into the
    # prefix, then re-chain via the module (0.08s in the wave-9 demo).
    forged = tmp_path / "forged.jsonl"
    forged.write_text(p.read_text(encoding="utf-8"), encoding="utf-8")
    lines = forged.read_text(encoding="utf-8").split("\n")
    forged_lines = [
        json.dumps({"claim_id": "FORGED-HISTORY-1", "severity": "LOW",
                    "recorded_at": "2026-01-02"}),
        json.dumps({"claim_id": "FORGED-HISTORY-2", "severity": "LOW",
                    "recorded_at": "2026-01-03"}),
        json.dumps({"claim_id": "FORGED-HISTORY-3", "severity": "LOW",
                    "recorded_at": "2026-01-04"}),
    ]
    forged.write_text("\n".join(forged_lines + lines), encoding="utf-8")
    # Re-chain through the module against the ORIGINAL witness (the
    # attacker cannot move the pin; the witness is carried forward).
    _append(forged, wp, {"claim_id": "POST-FORGERY"})
    violations = _verify(forged, wp)
    assert any("legacy prefix mismatch" in v for v in violations), violations
    # The pin itself is untouched by the re-chain.
    assert _witness(wp)["legacy_prefix_sha256"] == pin


def test_forgery_without_witness_copy_still_detected(tmp_path):
    """PROPERTY: forgery without witness still caught

Attacker copies only the log (no witness): the re-chain cannot
    establish a pin over the forged prefix because it fails the
    GENESIS anchor check; the anchor mismatch is reported."""
    p, _wp = _legacy_log_with_pin(tmp_path)
    forged = tmp_path / "forged2.jsonl"
    forged.write_text(p.read_text(encoding="utf-8"), encoding="utf-8")
    lines = forged.read_text(encoding="utf-8").split("\n")
    forged.write_text(
        json.dumps({"claim_id": "FORGED-HISTORY-1"}) + "\n"
        + "\n".join(lines), encoding="utf-8")
    wp2 = tmp_path / "witness2.json"
    _append(forged, wp2, {"claim_id": "POST-FORGERY"})
    w2 = json.loads(wp2.read_text(encoding="utf-8"))
    assert not w2.get("legacy_prefix_sha256"), w2  # no pin over forgery
    violations = falsification.verify(forged, witness_path=wp2)
    assert any("legacy anchor mismatch" in v for v in violations), violations


def test_old_witness_without_pin_skips_pin_check(tmp_path):
    """CHANGE-DETECTION: pins v1 backward compatibility"""
    p, _wp = _legacy_log_with_pin(tmp_path)
    wp_old = tmp_path / "witness-old.json"
    wp_old.write_text(json.dumps({"schema": "falsification-witness/1",
                                  "seq": 4, "entry_hash": "x"}), encoding="utf-8")
    # No pin in a v1 witness: no pin violation (only the head check,
    # which is stale here and therefore silent).
    violations = falsification.verify(p, witness_path=wp_old)
    assert not any("legacy prefix mismatch" in v for v in violations), violations


def test_pin_legacy_cli_roundtrip(tmp_path, capsys):
    """CHANGE-DETECTION: pins CLI pin behavior"""
    p, wp = _tmp_log(tmp_path), _tmp_witness(tmp_path)
    p.write_text('{"claim_id": "LEGACY-1"}\n', encoding="utf-8")
    _append(p, wp, {"claim_id": "REAL-1"})
    rc = falsification.main(["pin-legacy", "--path", str(p),
                             "--witness", str(wp)])
    assert rc == 0, capsys.readouterr().out
    pin = _witness(wp)["legacy_prefix_sha256"]
    assert isinstance(pin, str) and len(pin) == 64
    assert _verify(p, wp) == []


def test_pin_legacy_cli_refuses_forged_prefix(tmp_path, capsys):
    """PROPERTY: pin-legacy refuses a tampered prefix; never blesses"""
    p, wp = _tmp_log(tmp_path), _tmp_witness(tmp_path)
    p.write_text('{"claim_id": "LEGACY-1"}\n', encoding="utf-8")
    _append(p, wp, {"claim_id": "REAL-1"})
    # Tamper the prefix, then try to pin: must refuse, not bless.
    text = p.read_text(encoding="utf-8").replace("LEGACY-1", "LEGACY-X")
    p.write_text(text, encoding="utf-8")
    rc = falsification.main(["pin-legacy", "--path", str(p),
                             "--witness", str(wp)])
    assert rc == 1
    assert "REFUSED" in capsys.readouterr().err


# ---------------------------------------------------------------------------
# RIGOR R-9/R-1/R-4: frozen entry schema via rigor_policy (2026-10-10)
#
# Schema authority is rigor_policy.yaml (pipeline/rigor_policy.py):
# evidence_verdict [PROVEN, DISPROVEN, UNKNOWN], work_status [DONE,
# IN_FLIGHT, QUEUED, BLOCKED]; fix claims via kind=fix-claim with
# scope defaulting to INSTANCE_ONLY; bypasses via kind=claim-supersede.
# These tests pin the gate behavior on the append() path.
# ---------------------------------------------------------------------------

def test_policy_prose_status_rejected(tmp_path):
    """PROPERTY: frozen schema; prose status rejected fail-closed"""
    p, wp = _tmp_log(tmp_path), _tmp_witness(tmp_path)
    p.write_text("", encoding="utf-8")
    try:
        _append(p, wp, {"claim_id": "P1", "status": "fixed"})
    except ValueError as exc:
        assert "frozen" in str(exc)
    else:
        raise AssertionError("prose status must be rejected fail-closed")


def test_policy_typed_verdicts_accepted(tmp_path):
    """CHANGE-DETECTION: pins typed-verdict acceptance"""
    p, wp = _tmp_log(tmp_path), _tmp_witness(tmp_path)
    p.write_text("", encoding="utf-8")
    e = _append(p, wp, {"claim_id": "P2", "evidence_verdict": "UNKNOWN",
                        "work_status": "DONE"})
    assert e["entry"]["evidence_verdict"] == "UNKNOWN"
    assert e["entry"]["work_status"] == "DONE"


def test_policy_verdictless_entry_allowed(tmp_path):
    # R-9 grandfathering in practice: the gate checks keys present, so a
    # minimal entry with no verdict keys is not verdict-less-and-broken,
    # it is simply untyped (historical entries are grandfathered).
    """CHANGE-DETECTION: pins R-9 grandfathering"""
    p, wp = _tmp_log(tmp_path), _tmp_witness(tmp_path)
    p.write_text("", encoding="utf-8")
    e = _append(p, wp, {"claim_id": "P3"})
    assert "evidence_verdict" not in e["entry"]


def test_policy_fix_claim_defaults_instance_only(tmp_path):
    """PROPERTY: fix-claim scope defaults fail-safe"""
    p, wp = _tmp_log(tmp_path), _tmp_witness(tmp_path)
    p.write_text("", encoding="utf-8")
    e = _append(p, wp, {"claim_id": "P4", "kind": "fix-claim",
                        "evidence": ["proof script all green"]})
    assert e["entry"]["scope"] == "INSTANCE_ONLY"


def test_policy_fix_claim_requires_id_and_evidence(tmp_path):
    """PROPERTY: fix-claim requires id and evidence"""
    p, wp = _tmp_log(tmp_path), _tmp_witness(tmp_path)
    p.write_text("", encoding="utf-8")
    for bad in ({"kind": "fix-claim"},
                {"kind": "fix-claim", "claim_id": "  "},
                {"kind": "fix-claim", "claim_id": "P5"}):
        try:
            _append(p, wp, bad)
        except ValueError:
            pass
        else:
            raise AssertionError(
                f"fix-claim without id/evidence must fail: {bad}")


def test_policy_class_scope_requires_all_gates(tmp_path):
    """PROPERTY: CLASS scope requires all gates"""
    p, wp = _tmp_log(tmp_path), _tmp_witness(tmp_path)
    p.write_text("", encoding="utf-8")
    try:
        _append(p, wp, {"claim_id": "P6", "kind": "fix-claim",
                        "scope": "CLASS",
                        "evidence": ["x"],
                        "class_closure_evidence": {
                            "original_reproducer": "x"}})
    except ValueError as exc:
        assert "class_closure_evidence" in str(exc)
    else:
        raise AssertionError("CLASS scope without all gates must fail")


def test_policy_supersede_requires_links(tmp_path):
    """PROPERTY: supersede requires links"""
    p, wp = _tmp_log(tmp_path), _tmp_witness(tmp_path)
    p.write_text("", encoding="utf-8")
    try:
        _append(p, wp, {"claim_id": "P7", "kind": "claim-supersede"})
    except ValueError as exc:
        assert "supersedes_claim_id" in str(exc)
    else:
        raise AssertionError("supersede without links must fail")
    e = _append(p, wp, {"claim_id": "P7", "kind": "claim-supersede",
                        "supersedes_claim_id": "J-008-batch21-fix",
                        "defeating_probe_ref":
                            "track-j/scratch/wave25/p1_repro.py"})
    assert e["entry"]["supersedes_claim_id"] == "J-008-batch21-fix"


def test_policy_detector_requires_consumer_and_gate(tmp_path):
    """PROPERTY: detector requires consumer and gate"""
    p, wp = _tmp_log(tmp_path), _tmp_witness(tmp_path)
    p.write_text("", encoding="utf-8")
    try:
        _append(p, wp, {"claim_id": "P8", "kind": "detector"})
    except ValueError as exc:
        assert "consumer" in str(exc)
    else:
        raise AssertionError(
            "detector without consumer/enforcement must fail")


def test_policy_chain_fields_rejected(tmp_path):
    # A caller setting sealer-owned chain fields is a history rewrite:
    # fail-closed (R-3, R-9).
    """PROPERTY: sealer-owned chain fields rejected"""
    p, wp = _tmp_log(tmp_path), _tmp_witness(tmp_path)
    p.write_text("", encoding="utf-8")
    try:
        _append(p, wp, {"claim_id": "P9", "seq": 999})
    except ValueError as exc:
        assert "sealer-owned" in str(exc)
    else:
        raise AssertionError("chain-field injection must fail")
