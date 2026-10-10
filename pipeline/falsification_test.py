"""Tests for pipeline/falsification.py (HIGH J-020 2026-10-10).

The falsification log was forgeable: no chain, no readers. These tests pin
the tamper-evidence: append chains, verify passes, and both demonstrated
forgeries (altered entry, altered legacy prefix) are detected.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import falsification


def _tmp_log(tmp_path):
    return tmp_path / "falsification.jsonl"


def test_append_chains_and_verify_clean(tmp_path):
    p = _tmp_log(tmp_path)
    p.write_text("", encoding="utf-8")
    e1 = falsification.append(p, {"claim_id": "T1", "severity": "HIGH"})
    e2 = falsification.append(p, {"claim_id": "T2", "severity": "LOW"})
    assert e2["prev_hash"] == e1["entry_hash"]
    assert e1["seq"] == 1 and e2["seq"] == 2
    assert falsification.verify(p) == []


def test_tampered_entry_detected(tmp_path):
    p = _tmp_log(tmp_path)
    p.write_text("", encoding="utf-8")
    falsification.append(p, {"claim_id": "T1", "severity": "HIGH"})
    falsification.append(p, {"claim_id": "T2", "severity": "LOW"})
    lines = p.read_text(encoding="utf-8").split("\n")
    obj = json.loads(lines[0])
    obj["entry"]["severity"] = "LOW"  # in-place severity edit (J-020 demo)
    lines[0] = json.dumps(obj, sort_keys=True)
    p.write_text("\n".join(lines), encoding="utf-8")
    violations = falsification.verify(p)
    assert any("line 1" in v and "entry_hash mismatch" in v for v in violations), violations
    # The break is also visible downstream (link after the tamper).
    assert len(violations) >= 1


def test_forged_backdated_entry_detected(tmp_path):
    p = _tmp_log(tmp_path)
    p.write_text("", encoding="utf-8")
    falsification.append(p, {"claim_id": "REAL-1", "severity": "HIGH"})
    # Forged raw append (bypassing the module), mimicking the J-020 demo.
    with open(p, "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"claim_id": "FORGE-1", "severity": "LOW",
                             "recorded_at": "2026-01-01"}) + "\n")
    violations = falsification.verify(p)
    assert any("line 2" in v and "unchained entry after chained" in v
               for v in violations), violations


def test_legacy_prefix_anchored(tmp_path):
    p = _tmp_log(tmp_path)
    # Two legacy (pre-chain) lines, then chained appends.
    p.write_text('{"claim_id": "LEGACY-1"}\n{"claim_id": "LEGACY-2"}\n',
                 encoding="utf-8")
    e = falsification.append(p, {"claim_id": "NEW-1"})
    assert e["prev_hash"].startswith("GENESIS:")
    assert falsification.verify(p) == []
    # Tamper a legacy line: the anchor must break.
    text = p.read_text(encoding="utf-8").replace("LEGACY-1", "LEGACY-X")
    p.write_text(text, encoding="utf-8")
    violations = falsification.verify(p)
    assert any("legacy anchor mismatch" in v for v in violations), violations


def test_reordered_entries_detected(tmp_path):
    p = _tmp_log(tmp_path)
    p.write_text("", encoding="utf-8")
    falsification.append(p, {"claim_id": "A"})
    falsification.append(p, {"claim_id": "B"})
    falsification.append(p, {"claim_id": "C"})
    lines = [ln for ln in p.read_text(encoding="utf-8").split("\n") if ln.strip()]
    lines[1], lines[2] = lines[2], lines[1]
    p.write_text("\n".join(lines) + "\n", encoding="utf-8")
    violations = falsification.verify(p)
    assert any("prev_hash mismatch" in v for v in violations), violations


def test_append_rejects_non_json_fields(tmp_path):
    p = _tmp_log(tmp_path)
    p.write_text("", encoding="utf-8")
    try:
        falsification.append(p, {"bad": object()})
    except ValueError:
        return
    raise AssertionError("non-JSON fields must be rejected")


def test_cli_verify_roundtrip(tmp_path, capsys):
    p = _tmp_log(tmp_path)
    p.write_text("", encoding="utf-8")
    falsification.append(p, {"claim_id": "CLI-1"})
    assert falsification.main(["verify", "--path", str(p)]) == 0
    out = capsys.readouterr().out
    assert "chain OK" in out
