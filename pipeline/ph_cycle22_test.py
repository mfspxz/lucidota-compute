"""Track E batch8-cycle22: ledger-anchored legacy pin (wave11 HIGH).

The batch-6 witness pin was bypassed by the exact attack it was built
to stop (forge + re-chain + pin-legacy rc=0). This cycle moves the
anchor outside the writer's write domain: the proof-ledger
(append-only, hash-chained, independently auditable via `pl audit`).
First-write-wins: the earliest pin assertion is authoritative.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest

sys.path.insert(0, "/home/hatch/workspace/compute/pipeline")
import falsification

LIVE_LOG = Path("/home/hatch/workspace/compute/falsification.jsonl")
PL_BIN = Path("/home/hatch/workspace/proof-ledger/pl")


def _scratch_log(td: Path, n_chained: int = 3) -> tuple[Path, Path]:
    log = td / "falsification.jsonl"
    wp = td / "falsification.witness.json"
    log.write_text('{"seq": 1, "note": "legacy-a"}\n'
                   '{"seq": 2, "note": "legacy-b"}\n', encoding="utf-8")
    for i in range(n_chained):
        falsification.append(log, {"defect": f"T-{i}", "sev": "LOW"},
                             witness_path=wp)
    return log, wp


@pytest.fixture()
def ledger_env(tmp_path, monkeypatch):
    lp = tmp_path / "ledger.jsonl"
    monkeypatch.setenv("PL_LEDGER", str(lp))
    return lp


def test_pin_roundtrip(ledger_env):
    """MIXED: pin roundtrip and clean verify is a property; exact hex and size are pins"""
    td = ledger_env.parent
    log, wp = _scratch_log(td)
    rc = falsification.main(["pin-legacy", "--path", str(log),
                             "--witness", str(wp)])
    assert rc == 0
    pins = falsification.read_ledger_pins()
    assert len(pins) == 1
    assert len(pins[0][0]) == 64
    assert falsification.verify(log, witness_path=wp) == []


def test_second_pin_refused(ledger_env):
    """PROPERTY: first-write-wins"""
    td = ledger_env.parent
    log, wp = _scratch_log(td)
    assert falsification.main(["pin-legacy", "--path", str(log),
                               "--witness", str(wp)]) == 0
    ok, msg = falsification.publish_pin_to_ledger("ab" * 32, 99)
    assert not ok and "REFUSED" in msg
    # direct pl assert bypasses the helper: verify flags the conflict
    env = dict(os.environ)
    subprocess.run([str(PL_BIN), "assert", "id=falsification-legacy-pin",
                    "state=proven",
                    "evidence=legacy_prefix_sha256=" + "ab" * 32],
                   env=env, capture_output=True, check=False)
    v = falsification.verify(log, witness_path=wp)
    assert any("CONFLICT" in x for x in v)


def test_forge_rechain_pin_caught(ledger_env):
    """PROPERTY: wave-11 replay caught

Wave-11 replay: forge + re-chain + pin-legacy must not verify."""
    td = ledger_env.parent
    log, wp = _scratch_log(td)
    assert falsification.main(["pin-legacy", "--path", str(log),
                               "--witness", str(wp)]) == 0
    lines = log.read_text(encoding="utf-8").split("\n")
    first = next(i for i, ln in enumerate(lines)
                 if ln.strip() and json.loads(ln).get("entry_hash"))
    forged = ['{"seq": 900, "note": "forged"}']
    legacy_only = [ln for ln in lines[:first] + forged
                   if ln.strip() and not json.loads(ln).get("entry_hash")]
    log.write_text("\n".join(legacy_only) + "\n", encoding="utf-8")
    for i in range(2):
        falsification.append(log, {"defect": f"F-{i}"}, witness_path=wp)
    # pin-legacy on the forged log: refused (ledger pin exists)
    rc = falsification.main(["pin-legacy", "--path", str(log),
                             "--witness", str(wp)])
    assert rc == 1
    v = falsification.verify(log, witness_path=wp)
    assert any("LEDGER" in x for x in v)


def test_witness_rewrite_caught(ledger_env):
    """PROPERTY: witness rewrite caught by the ledger anchor

Attacker rewrites log AND witness pin in-domain: ledger fires."""
    td = ledger_env.parent
    log, wp = _scratch_log(td)
    assert falsification.main(["pin-legacy", "--path", str(log),
                               "--witness", str(wp)]) == 0
    lines = log.read_text(encoding="utf-8").split("\n")
    first = next(i for i, ln in enumerate(lines)
                 if ln.strip() and json.loads(ln).get("entry_hash"))
    forged = ['{"seq": 900, "note": "forged"}']
    legacy_only = [ln for ln in lines[:first] + forged
                   if ln.strip() and not json.loads(ln).get("entry_hash")]
    log.write_text("\n".join(legacy_only) + "\n", encoding="utf-8")
    for i in range(2):
        falsification.append(log, {"defect": f"W-{i}"}, witness_path=wp)
    # attacker fixes the witness pin to match the forgery
    legacy, _ = falsification._legacy_prefix(log.read_text(encoding="utf-8"))
    w = json.loads(wp.read_text(encoding="utf-8"))
    w["legacy_prefix_sha256"] = falsification._sha256_hex(legacy)
    wp.write_text(json.dumps(w), encoding="utf-8")
    v = falsification.verify(log, witness_path=wp)
    assert len(v) == 1 and "LEDGER" in v[0]


def test_head_truncation_caught(ledger_env):
    """PROPERTY: head truncation caught"""
    td = ledger_env.parent
    log, wp = _scratch_log(td, n_chained=5)
    assert falsification.main(["publish-head", "--path", str(log)]) == 0
    lines = [ln for ln in log.read_text(encoding="utf-8").split("\n")
             if ln.strip()]
    log.write_text("\n".join(lines[:-2]) + "\n", encoding="utf-8")
    v = falsification.verify(log, witness_path=wp)
    assert any("truncated" in x for x in v)


def test_no_pin_is_a_violation_fail_closed(ledger_env):
    """PROPERTY: missing pin is a violation, never a silent skip

HIGH ledger-deletion fail-open (wave13 2026-10-10): a missing pin
    is a violation, never a silent skip. Fresh setups must run
    pin-legacy before verify is meaningful."""
    td = ledger_env.parent
    log, wp = _scratch_log(td)
    v = falsification.verify(log, witness_path=wp)
    assert any("ledger_anchor_missing" in x for x in v), v


def test_deleted_ledger_is_a_violation(ledger_env):
    """PROPERTY: deleted ledger never verifies clean

The wave-13 deletion prelude: rm the ledger file after a pin was
    published, then re-chain a forgery. verify must NOT come back clean."""
    td = ledger_env.parent
    log, wp = _scratch_log(td)
    assert falsification.main(["pin-legacy", "--path", str(log),
                               "--witness", str(wp)]) == 0
    assert falsification.verify(log, witness_path=wp) == []
    # attacker deletes the ledger, then forges + re-chains (0.08s)
    ledger_env.unlink()
    lines = log.read_text(encoding="utf-8").split("\n")
    first = next(i for i, ln in enumerate(lines)
                 if ln.strip() and json.loads(ln).get("entry_hash"))
    forged = ['{"seq": 900, "note": "forged"}']
    legacy_only = [ln for ln in lines[:first] + forged
                   if ln.strip() and not json.loads(ln).get("entry_hash")]
    log.write_text("\n".join(legacy_only) + "\n", encoding="utf-8")
    for i in range(2):
        falsification.append(log, {"defect": f"D-{i}"}, witness_path=wp)
    v = falsification.verify(log, witness_path=wp)
    assert v, "forged log with deleted ledger must not verify clean"
    assert any("ledger_anchor_missing" in x for x in v), v


def test_identical_republish_is_noop_not_refused(ledger_env):
    """CHANGE-DETECTION: pins race no-op

LOW pin-publish race (wave13): re-publishing the identical pin
    (crashed publisher retrying) is a no-op, not a REFUSAL and not a
    conflict."""
    td = ledger_env.parent
    log, wp = _scratch_log(td)
    assert falsification.main(["pin-legacy", "--path", str(log),
                               "--witness", str(wp)]) == 0
    pins = falsification.read_ledger_pins()
    assert len(pins) == 1
    ok, msg = falsification.publish_pin_to_ledger(pins[0][0], None)
    assert ok and "no-op" in msg, msg
    # still exactly one pin assertion; verify stays clean
    assert len(falsification.read_ledger_pins()) == 1
    assert falsification.verify(log, witness_path=wp) == []


def test_distinct_republish_still_refused(ledger_env):
    """PROPERTY: first-write-wins on distinct pins

A DIFFERING second pin is still refused as conflicting-anchor
    tamper evidence (first-write-wins)."""
    td = ledger_env.parent
    log, wp = _scratch_log(td)
    assert falsification.main(["pin-legacy", "--path", str(log),
                               "--witness", str(wp)]) == 0
    ok, msg = falsification.publish_pin_to_ledger("ab" * 32, 99)
    assert not ok and "REFUSED" in msg, msg


def test_identical_duplicate_pins_are_not_conflict(ledger_env):
    """CHANGE-DETECTION: pins race dedup

Two identical pin assertions (crashed-publisher race that both
    wrote) are redundant, not conflicting tamper evidence."""
    td = ledger_env.parent
    log, wp = _scratch_log(td)
    assert falsification.main(["pin-legacy", "--path", str(log),
                               "--witness", str(wp)]) == 0
    pins = falsification.read_ledger_pins()
    env = dict(os.environ)
    subprocess.run([str(PL_BIN), "assert", "id=falsification-legacy-pin",
                    "state=proven",
                    "evidence=legacy_prefix_sha256=" + pins[0][0]],
                   env=env, capture_output=True, check=False)
    assert len(falsification.read_ledger_pins()) == 2
    v = falsification.verify(log, witness_path=wp)
    assert not any("CONFLICT" in x for x in v), v
    assert v == []


def test_live_log_ledger_anchored():
    """CHANGE-DETECTION: pins live ledger state; breaks if the live pin changes

The production log has its pin anchored in the live ledger."""
    pins = falsification.read_ledger_pins()
    assert len(pins) == 1, "live ledger must carry exactly one pin"
    assert pins[0][0] == "44dcdeca5b234d1e66f2691179315601559390002398659e1a9405c3adc69776"
    assert falsification.verify(LIVE_LOG) == []
