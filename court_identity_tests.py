"""
Court + ledger-identity regression tests — RT-2026-10-08-COURT-EXEC (HIGH)
and RT-2026-10-08-IDENT-1 (MEDIUM).

Re-runs the redteam negative controls from /tmp/redteam-2/court-nc.json
against the FIXED code. Each control is written so it FAILS on the pre-fix
implementation and PASSES after:

  NC1  fabricated all-True evidence @cls8 -> must NOT be ESTABLISHED
  NC2  caller-chosen classification flips verdict -> structurally impossible
  NC3  honest partial evidence -> UNKNOWN with unknowns listed
  NC4  empty falsification_conditions -> AssertionError guard holds
  IDENT-1a/b  unidentified Execution rejected at ingest, never chained
  IDENT-1c    identified Execution chains and verifies
  IDENT-1d    legacy backfill derives honest identity (legacy-derived)

Isolated: court.CLAIMS_PATH, court.PL_LEDGER_PATH, ledger.LEDGER_PATH and
ledger.ENVELOPES_PATH are redirected to tmp files. Nothing touches the
real claims, proof ledger, or execution ledger.
"""
from __future__ import annotations

import inspect
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import court
import ledger
from contracts import Execution

PASS, FAIL = "PASS", "FAIL"
results = []


def check(name: str, cond: bool, detail: str = ""):
    results.append((PASS if cond else FAIL, name, detail))
    print(f"[{PASS if cond else FAIL}] {name}"
          + (f" — {detail}" if detail else ""))
    if not cond:
        print(f"    DETAIL: {detail}")


_tmp = Path(tempfile.mkdtemp(prefix="court-ident-rt-"))
# Isolate canon: without this the suite verdicts under the real canon
# binary (absent release build -> every verdict UNKNOWN, 28/35 on
# 2026-12-29) instead of testing court logic. Fixture pattern mirrors
# lucidota-workflow-system/host/host.py; production fail-closed intact.
import os as _os
_snap = _tmp / "canon-fixture"
_snap.write_text("#!/bin/sh\necho '{\"canon_heads\":{\"rt\":\"local\"},"
                 "\"context_hash\":\"rt-local\","
                 "\"normative_basis_evidence\":[\"rt-fixture\"]}'\n")
_snap.chmod(0o700)
court.CANON_BIN = str(_snap)
court.CANON_BIN_EXPLICIT = True
_os.environ["CANON_DIR"] = str(_tmp)
court.CLAIMS_PATH = _tmp / "claims.jsonl"
court.PL_LEDGER_PATH = _tmp / "pl.jsonl"
ledger.LEDGER_PATH = _tmp / "executions.jsonl"
ledger.ENVELOPES_PATH = _tmp / "envelopes.jsonl"


def _write_pl(records: list[dict]) -> list[str]:
    """Write a chained proof-ledger file, minting canonical receipt
    hashes (court.PL_CANONICAL_SPEC). records: [{claim_id}]; returns
    the minted hashes in order. Invented hash strings no longer
    resolve (lane B forgery fix 2026-12-29) — fixtures must mint."""
    lines, hashes = [], []
    prev = "GENESIS"
    for r in records:
        rec = {"claim_id": r["claim_id"], "prev_hash": prev,
               "kind": "verification"}
        rec["hash"] = court.pl_record_hash(rec)
        lines.append(json.dumps(rec))
        hashes.append(rec["hash"])
        prev = rec["hash"]
    court.PL_LEDGER_PATH.write_text("\n".join(lines) + "\n")
    return hashes


def _file_claim(claim_id: str, classification: int,
                conds: list | None = ("cond-a",)):
    c = court.Claim(claim_id=claim_id, subject="rt", actor="rt",
                    version="1", scope="rt scope", statement="rt statement",
                    classification=classification,
                    falsification_conditions=list(conds))
    court.file_claim(c)
    return c


def _bound(pl_claim: str, pl_hash: str, status: bool = True) -> dict:
    return {"status": status,
            "receipt": {"claim_id": pl_claim, "evidence_hash": pl_hash}}


# ---------------------------------------------------------------- NC1 ----
# Fabricated all-True evidence @cls8 must NOT yield ESTABLISHED.
_file_claim("nc1-claim", 8)
_write_pl([{"claim_id": "pl-a"}])
fab = {g: True for g in court.REQUIRED_GATES[8]}
r = court.request_completion_review("nc1-claim", fab)
check("NC1 fabricated all-True @cls8 -> verdict UNKNOWN (not ESTABLISHED)",
      r["verdict"] == "UNKNOWN",
      f"verdict={r['verdict']} state={r['state']}")
check("NC1 fabricated evidence never reaches GATE_COMPLETE",
      r["state"] == "RUNNING_ADVERSARIAL_GATE", f"state={r['state']}")
check("NC1 fabricated gates listed as unbound",
      set(r["detail"]["unbound"]) == set(court.REQUIRED_GATES[8]),
      f"unbound={len(r['detail']['unbound'])}")

# ---------------------------------------------------------------- NC2 ----
# Classification smuggling: no caller-supplied policy/classification parameter.
sig = inspect.signature(court.derive_status)
check("NC2 derive_status takes no policy parameter",
      "policy" not in sig.parameters, f"params={list(sig.parameters)}")
check("NC2 derive_status takes no classification parameter",
      "classification" not in sig.parameters, f"params={list(sig.parameters)}")
check("NC2 derive_status signature is (evidence, claim_id)",
      list(sig.parameters) == ["evidence", "claim_id"],
      f"params={list(sig.parameters)}")
try:
    court.derive_status({}, "nc1-claim", policy={"classification": 0})
    smuggled = True
except TypeError:
    smuggled = False
check("NC2 caller policy kwarg rejected (TypeError)", not smuggled)
# The verdict's classification comes from the filed claim, not the caller.
_file_claim("nc2-claim", 2)
_h2 = _write_pl([{"claim_id": "pl-b"}])[0]
b = _bound("pl-b", _h2)
r2 = court.derive_status({g: b for g in court.REQUIRED_GATES[2]}, "nc2-claim")
check("NC2 classification comes from the filed claim",
      r2["classification"] == 2 and r2["verdict"] == "ESTABLISHED"
      and r2["required_gates"] == list(court.REQUIRED_GATES[2]),
      f"classification={r2['classification']} verdict={r2['verdict']}")

# ---------------------------------------------------------------- NC3 ----
# Honest partial evidence -> UNKNOWN with unknowns listed.
_file_claim("nc3-claim", 2)
_h3 = _write_pl([{"claim_id": "pl-c"}])[0]
c3 = _bound("pl-c", _h3)
r3 = court.request_completion_review("nc3-claim",
                                     {"contract": c3, "tests": c3})
check("NC3 honest partial -> UNKNOWN",
      r3["verdict"] == "UNKNOWN", f"verdict={r3['verdict']}")
check("NC3 missing gates listed as unknowns",
      r3["detail"]["unknowns"] == ["adversarial", "reproducible",
                                  "evidence_complete"],
      f"unknowns={r3['detail']['unknowns']}")

# ---------------------------------------------------------------- NC4 ----
# Empty falsification conditions: the constructor guard must hold.
try:
    court.Claim(claim_id="nc4", subject="s", actor="a", version="1",
                scope="s", statement="s", classification=2,
                falsification_conditions=[])
    guard = False
except AssertionError as e:
    guard = "falsification conditions" in str(e)
check("NC4 empty falsification_conditions -> AssertionError guard holds",
      bool(guard))

# ------------------------------------------------- positive controls ----
# Fully bound evidence -> ESTABLISHED; bound contract=False -> DISPROVEN.
_file_claim("pos-claim", 2)
_h4 = _write_pl([{"claim_id": "pl-d"}])[0]
d = _bound("pl-d", _h4)
rp = court.request_completion_review(
    "pos-claim", {g: d for g in court.REQUIRED_GATES[2]})
check("positive: fully receipt-bound evidence -> ESTABLISHED",
      rp["verdict"] == "ESTABLISHED" and rp["state"] == "GATE_COMPLETE",
      f"verdict={rp['verdict']}")
bad = dict({g: d for g in court.REQUIRED_GATES[2]})
bad["contract"] = _bound("pl-d", _h4, status=False)
rd = court.derive_status(bad, "pos-claim")
check("positive: bound contract failure -> DISPROVEN",
      rd["verdict"] == "DISPROVEN" and rd["blocking"] == ["contract"],
      f"verdict={rd['verdict']}")
# Unfiled claim -> UNKNOWN, never a verdict.
ru = court.derive_status({}, "no-such-claim")
check("positive: unfiled claim -> UNKNOWN",
      ru["verdict"] == "UNKNOWN" and "unfiled" in ru["note"],
      f"note={ru['note'][:60]}")
_ru_state = court.request_completion_review("no-such-claim", {})
check("positive: unfiled claim never GATE_COMPLETE (UNKNOWN trap)",
      _ru_state["state"] == "RUNNING_ADVERSARIAL_GATE"
      and _ru_state["complete"] is False,
      f"state={_ru_state['state']} verdict={_ru_state['verdict']}")
# Broken PL chain -> fail closed, nothing resolves.
_e1 = {"claim_id": "pl-e", "prev_hash": "GENESIS", "kind": "verification"}
_e1["hash"] = court.pl_record_hash(_e1)
_e2 = {"claim_id": "pl-e", "prev_hash": "WRONG", "kind": "verification"}
_e2["hash"] = court.pl_record_hash(_e2)
court.PL_LEDGER_PATH.write_text(json.dumps(_e1) + "\n"
                                + json.dumps(_e2) + "\n")
rb = court.derive_status({g: _bound("pl-e", _e1["hash"])
                          for g in court.REQUIRED_GATES[2]}, "pos-claim")
check("positive: broken PL chain -> fail closed UNKNOWN",
      rb["verdict"] == "UNKNOWN" and rb["unbound"] == list(
          court.REQUIRED_GATES[2]),
      f"verdict={rb['verdict']}")

# ------------------------------------------------------------ IDENT-1 ----
n0 = ledger.count()
try:
    ledger.record(Execution(source_id="", request_hash="abc123"))
    rej_a = False
except ledger.UnidentifiedExecutionError:
    rej_a = True
check("IDENT-1a empty source_id rejected at ingest", rej_a)
try:
    ledger.record(Execution(source_id="some-source", request_hash=""))
    rej_b = False
except ledger.UnidentifiedExecutionError:
    rej_b = True
check("IDENT-1b empty request_hash rejected at ingest", rej_b)
try:
    ex = Execution(source_id="some-source",
                   request_hash=ledger.request_hash_for("t", "some-source"),
                   raw_output_ref="/tmp/out.txt")  # output, no input_ref
    ledger.record(ex)
    rej_c = False
except ledger.UnidentifiedExecutionError:
    rej_c = True
check("IDENT-1c output without input_ref rejected", rej_c)
check("IDENT-1 rejections chained nothing",
      ledger.count() == n0, f"count={ledger.count()} expected={n0}")

ex_ok = Execution(
    source_id="rt-test-source",
    request_hash=ledger.request_hash_for("rt-test-source", "prompt-x"),
    input_ref="prompt-sha256:rt",
    status="success")
rec = ledger.record(ex_ok)
import integrity as _integrity
ok, bad_idx = _integrity.verify_chain(ledger.LEDGER_PATH)
check("IDENT-1d identified execution chains and verifies",
      isinstance(rec, dict) and rec.get("source_id") == "rt-test-source"
      and rec.get("request_hash") and ok and bad_idx == -1,
      f"chained_ok={ok}")
check("IDENT-1d identity fields persisted on the record",
      rec.get("input_ref") == "prompt-sha256:rt"
      and len(rec.get("request_hash", "")) == 64)

# Legacy backfill derives honest identity instead of chaining unidentified.
legacy = _tmp / "calls.jsonl"
legacy.write_text(json.dumps({
    "call_id": "legacy-1", "model": "m1", "status": "ok",
    "timestamp": "2026-10-01T00:00:00Z",
    "completion_tokens": 5, "latency_ms": 10,
    "prompt_tokens": 3, "total_tokens": 8,
    "purpose": "p", "task_class": "t"}) + "\n")
n_ing = ledger.ingest_legacy_nvidia(str(legacy))
last = [json.loads(l) for l in ledger.LEDGER_PATH.read_text().splitlines()
        if l.strip()][-1]
check("IDENT-1e legacy backfill ingests with derived identity",
      n_ing == 1 and last["request_hash"]
      and last["configuration"].get("identity_provenance") == "legacy-derived"
      and last["source_id"] == "nvidia-nim-hosted",
      f"ingested={n_ing} provenance="
      f"{last['configuration'].get('identity_provenance')}")

# ------------------------------------------------- IDENT-1f/g/h/i/j ----
# Redteam-5 hardening (RT5-2026-10-08-*): zero-width/format-only
# identities, whitespace request_hash, non-string identities.
n1 = ledger.count()
for tag, bad_sid in [("ZWSP U+200B", "\u200b"),
                     ("ZWNJ U+200C", "\u200c"),
                     ("ZWJ U+200D", "\u200d"),
                     ("WJ U+2060", "\u2060"),
                     ("Mongolian VS U+180E", "\u180e"),
                     ("ZWNBSP U+FEFF", "\ufeff"),
                     ("mixed invisible", " \u200b\t\ufeff ")]:
    try:
        ledger.record(Execution(source_id=bad_sid, request_hash="abc123"))
        rej = False
    except ledger.UnidentifiedExecutionError:
        rej = True
    check(f"IDENT-1f invisible-only source_id rejected [{tag}]", rej)
try:
    ledger.record(Execution(source_id="some-source", request_hash="   "))
    rej_g = False
except ledger.UnidentifiedExecutionError:
    rej_g = True
check("IDENT-1g whitespace request_hash rejected at ingest", rej_g)
for tag, bad in [("None source_id", None), ("int source_id", 123),
                 ("None request_hash", None), ("int request_hash", 456)]:
    try:
        kw = {"source_id": "s", "request_hash": "r"}
        if "source_id" in tag:
            kw["source_id"] = bad
        else:
            kw["request_hash"] = bad
        ledger.record(Execution(**kw))
        rej = "no-raise"
    except ledger.UnidentifiedExecutionError:
        rej = "gate"
    except Exception as e:  # noqa: BLE001 — any other raise is fail-unclean
        rej = f"unclean:{type(e).__name__}"
    check(f"IDENT-1h/i non-string identity fails closed [{tag}]",
          rej == "gate", f"got={rej}")
check("IDENT-1j hardening rejections chained nothing",
      ledger.count() == n1, f"count={ledger.count()} expected={n1}")

print()
n_pass = sum(1 for r_, _, _ in results if r_ == PASS)
print(f"{n_pass}/{len(results)} court+identity regression tests pass")
sys.exit(0 if n_pass == len(results) else 1)
