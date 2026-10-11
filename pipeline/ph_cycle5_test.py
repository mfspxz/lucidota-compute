"""Product-hardening batch 5, cycle 14: provenance + budget semantics.

- MEDIUM wave7 torn-read: run receipts carry pipeline_code_ref
  (tree_sha256 over pipeline/*.py + git HEAD/dirty), so receipts from
  different code states are distinguishable. DRIVER.md documents the
  atomic-edit discipline for pipeline/.
- MEDIUM J-020-residual (wave7): falsification chain-head witness file.
  Out-of-band truncation/rewrite is detected; the module-consistent
  full rewrite boundary is pinned as a documented residual.
- MEDIUM track-f: deterministic units are exempt from the
  Max-Provider-Calls budget (batch 4 already counted true invocations;
  this test pins the exemption at the driver level).

Zero provider calls: fake adapters only. Synthetic work orders only.
"""

import json
from pathlib import Path

import pytest

import driver
from driver import _pipeline_code_ref
from driver_dispatch import FakeAdapter, FakeDispatchClient
import falsification
from falsification import append as fl_append, verify as fl_verify


# ---------------------------------------------------------------------------
# pipeline code identity
# ---------------------------------------------------------------------------

def test_c14_code_ref_stable_and_shaped():
    # MIXED: two reads agree (PROPERTY); kind/hash/files/git_head shape pins (CHANGE-DETECTION)
    """MIXED: code-ref stability is a property; kind, hex length, and counts are pins

Two reads of the live tree agree; shape is pinned."""
    a = _pipeline_code_ref()
    b = _pipeline_code_ref()
    assert a == b
    assert a["kind"] == "pipeline-tree/4"
    assert len(a["tree_sha256"]) == 64
    assert a["files"] > 50  # the real pipeline tree, not an empty dir
    assert len(a.get("git_head", "")) == 40  # this tree is a git repo


def test_c14_code_ref_sensitive_to_bytes(tmp_path):
    """PROPERTY: one-byte change moves the hash

One changed byte (or one added file) changes the tree hash: a
    torn-but-valid edit produces a distinguishable receipt."""
    d = tmp_path / "p"
    d.mkdir()
    (d / "a.py").write_text("x = 1\n", encoding="utf-8")
    (d / "b.py").write_text("y = 2\n", encoding="utf-8")
    base = _pipeline_code_ref(d)["tree_sha256"]
    (d / "a.py").write_text("x = 2\n", encoding="utf-8")
    assert _pipeline_code_ref(d)["tree_sha256"] != base
    (d / "c.py").write_text("z = 3\n", encoding="utf-8")
    assert _pipeline_code_ref(d)["tree_sha256"] != base


def test_c14_code_ref_in_receipt(tmp_path, monkeypatch):
    # CHANGE-DETECTION: pins receipt code-ref field shape; update freely on behavior change; never cite as proof
    """MIXED: receipt sealing the code ref is a property; equality with the live ref is a pin

A driver run seals pipeline_code_ref into the run receipt."""
    monkeypatch.chdir(tmp_path)
    wo = tmp_path / "wo.txt"
    wo.write_text(
        "Objective: Seal the code identity.\n"
        "\n"
        "Development rules:\n"
        "- Preserve existing work.\n"
        "- Reuse the existing stack.\n"
        "- Keep deterministic logic deterministic.\n"
        "- Do not exceed assigned resource limits.\n"
        "\n"
        "Goal 1 [implement]: Write the probe unit.\n"
        "Done-When: probe unit yields one artifact\n",
        encoding="utf-8")
    rd = tmp_path / "runs"
    args = driver.parse_args([str(wo), "--live", "--run-dir", str(rd)])
    adapter = FakeAdapter(
        text_fn=lambda env: "the probe unit writes and yields probe "
                            "artifact bytes as specified")
    rc = driver.run_exec(args, "live", wo, wo.read_bytes(), adapter=adapter,
                         dispatch_client=FakeDispatchClient(),
                         sleep_fn=lambda s: None)
    assert rc == 0
    receipt = json.loads((rd / "run-receipt.json").read_text(
        encoding="utf-8"))
    ref = receipt["pipeline_code_ref"]
    assert ref["kind"] == "pipeline-tree/4"
    assert len(ref["tree_sha256"]) == 64
    assert ref["tree_sha256"] == _pipeline_code_ref()["tree_sha256"]


# ---------------------------------------------------------------------------
# falsification chain-head witness
# ---------------------------------------------------------------------------

def _wlog(tmp_path):
    log = tmp_path / "falsification.jsonl"
    wit = tmp_path / "falsification.witness.json"
    return log, wit


def test_c14_witness_truncation_detected(tmp_path):
    """PROPERTY: out-of-band truncation detected

Dropping the tail entry: the in-file chain still verifies, but
    the witness (published head ahead of the log tail) breaks."""
    log, wit = _wlog(tmp_path)
    for i in range(3):
        fl_append(log, {"claim_id": f"c{i}", "severity": "LOW"},
                  witness_path=wit)
    assert fl_verify(log, witness_path=wit) == []
    lines = log.read_text(encoding="utf-8").strip().split("\n")
    log.write_text("\n".join(lines[:-1]) + "\n", encoding="utf-8")
    violations = fl_verify(log, witness_path=wit)
    assert any("truncat" in v for v in violations), violations


def test_c14_witness_rewrite_detected(tmp_path):
    """PROPERTY: out-of-band rewrite detected

Rewriting the tail entry's severity and recomputing its hash by
    hand (without touching the witness): the witness hash diverges."""
    log, wit = _wlog(tmp_path)
    for i in range(2):
        fl_append(log, {"claim_id": f"c{i}", "severity": "LOW"},
                  witness_path=wit)
    lines = log.read_text(encoding="utf-8").strip().split("\n")
    obj = json.loads(lines[-1])
    obj["entry"]["severity"] = "CRITICAL"
    # Attacker recomputes the entry hash by hand (the wave7 shape), but
    # never updates the witness file.
    obj["entry_hash"] = falsification._entry_hash(
        obj["prev_hash"], obj["seq"], obj["chained_at"], obj["entry"])
    lines[-1] = json.dumps(obj, sort_keys=True)
    log.write_text("\n".join(lines) + "\n", encoding="utf-8")
    violations = fl_verify(log, witness_path=wit)
    assert any("witness mismatch" in v for v in violations), violations


def test_c14_witness_rewrite_boundary(tmp_path):
    # CHANGE-DETECTION: pins the documented module-consistent rewrite residual; update if closed; never cite as proof
    """CHANGE-DETECTION: pins the documented residual boundary

Documented residual: a full rewrite performed THROUGH this
    module forges the witness consistently, so verify() passes. The
    witness defeats out-of-band edits, not a knowledgeable writer with
    access to both files (true independence needs the ledger)."""
    log, wit = _wlog(tmp_path)
    fl_append(log, {"claim_id": "real", "severity": "HIGH"},
              witness_path=wit)
    # Attacker wipes the log and rewrites history via the module.
    log.unlink()
    fl_append(log, {"claim_id": "forged", "severity": "LOW"},
              witness_path=wit)
    assert fl_verify(log, witness_path=wit) == []


def test_c14_witness_missing_is_not_a_violation(tmp_path):
    """CHANGE-DETECTION: pins fresh-setup compatibility

Fresh setups without a witness file still verify clean."""
    log, wit = _wlog(tmp_path)
    fl_append(log, {"claim_id": "c0", "severity": "LOW"},
              witness_path=tmp_path / "elsewhere.json")
    assert fl_verify(log, witness_path=wit) == []


# ---------------------------------------------------------------------------
# track-f: deterministic units never spend the provider-call budget
# ---------------------------------------------------------------------------

WO_BUDGET = """Objective: Prove deterministic units never spend budget.

Max-Provider-Calls: 2

Development rules:
- Preserve existing work.
- Reuse the existing stack.
- Keep deterministic logic deterministic.
- Do not exceed assigned resource limits.

Goal 1 [implement]: Write the probe unit.
Done-When: probe unit yields one artifact

Goal 2 [implement]: Write the deterministic hello unit.
Deterministic: true
Artifact-File: hello.py
Done-When: deterministic hello artifact sealed
"""

HELLO_PY = '# write the deterministic hello unit\nprint("deterministic hello")\n'


def test_c14_deterministic_exempt_from_budget(tmp_path, monkeypatch):
    """PROPERTY: deterministic units never spend budget

The track-f repro shape (budget 2: one live goal + one
    deterministic goal + the T1 kit): the deterministic unit must not be
    blocked, and the budget must count true invocations only.

    Old (batch-2) counting treated every dispatch as a call: live(1) +
    deterministic(1) = 2/2, and the T1 kit would block. True counting:
    live(1) + deterministic(0) = 1, the T1 kit dispatches, used == 2.
    """
    monkeypatch.chdir(tmp_path)
    (tmp_path / "hello.py").write_text(HELLO_PY, encoding="utf-8")
    wo = tmp_path / "wo.txt"
    wo.write_text(WO_BUDGET, encoding="utf-8")
    rd = tmp_path / "runs"
    args = driver.parse_args([str(wo), "--live", "--run-dir", str(rd)])
    adapter = FakeAdapter(
        text_fn=lambda env: "the probe unit writes and yields probe "
                            "artifact bytes as specified")
    rc = driver.run_exec(args, "live", wo, wo.read_bytes(), adapter=adapter,
                         dispatch_client=FakeDispatchClient(),
                         sleep_fn=lambda s: None)
    assert rc == 0
    receipt = json.loads((rd / "run-receipt.json").read_text(
        encoding="utf-8"))
    assert receipt["blocked"] == [], receipt["blocked"]
    assert receipt["provider_call_budget"] == {"max": 2, "used": 2}
    # Both T3 units completed; the deterministic one's sealed artifact
    # is the operator-authored file bytes verbatim.
    t3 = [a for a in receipt["attempts"] if a["tier"] == 3]
    assert len(t3) == 2, f"both T3 units attempted: {len(t3)}"
    assert all(a["terminal_state"] == "completed" for a in t3)
    texts = []
    for a in t3:
        ref = a["attempt_receipt"]["artifact_ref"]
        texts.append(Path(ref).read_bytes())
    assert HELLO_PY.encode("utf-8") in texts
