"""
Court PL-receipt forgery regression — lane B, 2026-12-29.

Hole (reproduced pre-fix): court checked prev_hash linkage only, never
recomputed a record hash, so an invented receipt
{"claim_id": "invented", "hash": "totally-made-up", "prev_hash": "GENESIS"}
bound all gates -> ESTABLISHED / GATE_COMPLETE.

Fix: every PL record must recompute under PL Canonical JSON v1
(court.PL_CANONICAL_SPEC, recovered from proof-ledger/rs/src/canon.rs +
ledger.rs verify_chain). Invented / mutated / shuffled / dup-key /
float / non-GENESIS records fail closed: verdict UNKNOWN, gates unbound,
never GATE_COMPLETE. Canonically bound receipts still ESTABLISHED;
missing evidence/receipts still UNKNOWN; bound contract=False still
DISPROVEN.

Isolated: claims + PL redirected to tmp; canon fixture; the real proof
ledger is only READ (index verification) in the last check.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import court  # noqa: E402

PASS, FAIL = "PASS", "FAIL"
results = []


def check(name, cond, detail=""):
    results.append((PASS if cond else FAIL, name))
    print(f"[{PASS if cond else FAIL}] {name}"
          + (f" — {detail}" if detail else ""))


_tmp = Path(tempfile.mkdtemp(prefix="court-pl-forgery-"))
_snap = _tmp / "canon-fixture"
_snap.write_text("#!/bin/sh\necho '{\"canon_heads\":{\"fb\":\"local\"},"
                 "\"context_hash\":\"fb-local\","
                 "\"normative_basis_evidence\":[\"fb-fixture\"]}'\n")
_snap.chmod(0o700)
court.CANON_BIN = str(_snap)
court.CANON_BIN_EXPLICIT = True
os.environ["CANON_DIR"] = str(_tmp)
court.CLAIMS_PATH = _tmp / "claims.jsonl"
court.PL_LEDGER_PATH = _tmp / "pl.jsonl"
court.file_claim(court.Claim(
    claim_id="fb-claim", subject="forgery", actor="laneB", version="1",
    scope="pl receipt binding", statement="bound gates establish",
    classification=0,
    falsification_conditions=["invented receipt establishes"]))
GATES = court.REQUIRED_GATES[0]
_mtime_ns = [time.time_ns()]


def write_pl_raw(text: str):
    court.PL_LEDGER_PATH.write_text(text)
    _mtime_ns[0] += 1_000_000  # defeat mtime-cache ambiguity between cases
    os.utime(court.PL_LEDGER_PATH, ns=(_mtime_ns[0], _mtime_ns[0]))


def mint(records: list[dict]) -> list[dict]:
    """Canonically mint a chain from record bodies (prev_hash filled)."""
    out, prev = [], "GENESIS"
    for body in records:
        rec = dict(body, prev_hash=prev)
        rec["hash"] = court.pl_record_hash(rec)
        out.append(rec)
        prev = rec["hash"]
    return out


def write_pl(records: list[dict]):
    write_pl_raw("".join(json.dumps(r) + "\n" for r in records))


def verdict(receipt_claim: str, receipt_hash: str, status=True) -> dict:
    ev = {g: {"status": status,
              "receipt": {"claim_id": receipt_claim,
                          "evidence_hash": receipt_hash}} for g in GATES}
    return court.request_completion_review("fb-claim", ev)


def expect_unknown(name, r):
    check(name, r["verdict"] == "UNKNOWN"
          and r["state"] == "RUNNING_ADVERSARIAL_GATE"
          and r["complete"] is False,
          f"verdict={r['verdict']} state={r['state']}")


# --- spec pin: canonical bytes + hash are exactly PL Canonical JSON v1 ---
check("spec: canonical bytes sorted/compact/raw-utf8",
      court.canonical_pl_bytes({"b": 2, "a": {"y": "café", "x": [1, True, None]}})
      == '{"a":{"x":[1,true,null],"y":"café"},"b":2}'.encode())
check("spec: hash = sha256 of canonical bytes, hash field excluded",
      court.pl_record_hash({"a": 1, "hash": "ignored"})
      == hashlib.sha256(b'{"a":1}').hexdigest())

# --- positive: canonically bound multi-record chain -> ESTABLISHED ---
chain = mint([{"claim_id": "pl-1", "kind": "claim", "text": "café — 日本語"},
              {"claim_id": "pl-2", "kind": "verification", "result": "pass",
               "exit_code": 0, "probe": {"kind": "file", "path": "/x"}}])
write_pl(chain)
r = verdict("pl-2", chain[1]["hash"])
check("bound: canonical chain -> ESTABLISHED/GATE_COMPLETE",
      r["verdict"] == "ESTABLISHED" and r["state"] == "GATE_COMPLETE",
      f"verdict={r['verdict']}")

# key-order/whitespace shuffle of the raw lines: same records, still bound
write_pl_raw("".join(
    "{ " + ", ".join(f'{json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}'
                      for k, v in reversed(list(rec.items()))) + " }\n"
    for rec in chain))
r = verdict("pl-2", chain[1]["hash"])
check("bound: raw key-order shuffle still ESTABLISHED (canonical)",
      r["verdict"] == "ESTABLISHED", f"verdict={r['verdict']}")

# bound failures keep their verdicts
ev = {g: {"status": True, "receipt": {"claim_id": "pl-2",
                                      "evidence_hash": chain[1]["hash"]}}
      for g in GATES}
ev["contract"] = {"status": False, "receipt": ev["contract"]["receipt"]}
check("bound: contract=False -> DISPROVEN",
      court.derive_status(ev, "fb-claim")["verdict"] == "DISPROVEN")
ev["contract"] = {"status": True, "receipt": ev["contract"]["receipt"]}
ev["tests"] = {"status": False, "receipt": ev["tests"]["receipt"]}
check("bound: tests=False -> NOT_ESTABLISHED",
      court.derive_status(ev, "fb-claim")["verdict"] == "NOT_ESTABLISHED")

# --- forgery: invented receipts ---
write_pl_raw(json.dumps({"claim_id": "invented", "hash": "totally-made-up",
                         "prev_hash": "GENESIS",
                         "kind": "verification"}) + "\n")
expect_unknown("forgery: invented hash string -> UNKNOWN",
               verdict("invented", "totally-made-up"))
fake64 = "ab" * 32
write_pl_raw(json.dumps({"claim_id": "invented", "hash": fake64,
                         "prev_hash": "GENESIS",
                         "kind": "verification"}) + "\n")
expect_unknown("forgery: invented 64-hex hash -> UNKNOWN",
               verdict("invented", fake64))
# invented record appended after an honest chain poisons the chain
forged_tail = dict(chain[1], claim_id="invented", hash="cd" * 32,
                   prev_hash=chain[1]["hash"])
write_pl(chain + [forged_tail])
expect_unknown("forgery: invented tail record -> UNKNOWN (fail closed)",
               verdict("invented", "cd" * 32))
expect_unknown("forgery: honest receipt in poisoned chain -> UNKNOWN",
               verdict("pl-2", chain[1]["hash"]))

# --- mutation: any content change after minting breaks the hash ---
for name, mutate in [
        ("result pass->fail", lambda rec: rec.update(result="fail")),
        ("extra field added", lambda rec: rec.update(note="trust me")),
        ("claim_id swapped", lambda rec: rec.update(claim_id="pl-9")),
        ("exit_code 0->1", lambda rec: rec.update(exit_code=1)),
        ("hash char flipped",
         lambda rec: rec.update(hash=("0" if rec["hash"][0] != "0" else "1")
                                + rec["hash"][1:]))]:
    mutated = [dict(chain[0]), dict(chain[1])]
    mutate(mutated[1])
    write_pl(mutated)
    expect_unknown(f"mutation: {name} -> UNKNOWN",
                   verdict(mutated[1]["claim_id"], mutated[1]["hash"]))
# bool/int confusion: true minted, 1 presented (canonical bytes differ)
bchain = mint([{"claim_id": "pl-b", "kind": "verification", "ok": True}])
bmut = [dict(bchain[0], ok=1)]
write_pl(bmut)
expect_unknown("mutation: true->1 -> UNKNOWN",
               verdict("pl-b", bchain[0]["hash"]))

# --- shuffle / reorder / replay ---
write_pl([chain[1], chain[0]])
expect_unknown("shuffle: swapped records -> UNKNOWN",
               verdict("pl-2", chain[1]["hash"]))
write_pl(list(reversed(chain)))
expect_unknown("shuffle: reversed chain -> UNKNOWN",
               verdict("pl-1", chain[0]["hash"]))
write_pl(chain + [chain[1]])  # replayed record: prev_hash no longer links
expect_unknown("replay: duplicated tail record -> UNKNOWN",
               verdict("pl-2", chain[1]["hash"]))

# --- malformed canonical forms ---
dup = ('{"claim_id": "pl-d", "claim_id": "pl-e", "prev_hash": "GENESIS", '
       '"kind": "verification", "hash": "%s"}\n'
       % court.pl_record_hash({"claim_id": "pl-e", "prev_hash": "GENESIS",
                               "kind": "verification"}))
write_pl_raw(dup)
expect_unknown("malformed: duplicate keys -> UNKNOWN",
               verdict("pl-e", court.pl_record_hash(
                   {"claim_id": "pl-e", "prev_hash": "GENESIS",
                    "kind": "verification"})))
fchain = mint([{"claim_id": "pl-f", "kind": "verification"}])
frec = dict(fchain[0], score=1.5)  # float: outside canonical spec
write_pl_raw(json.dumps(frec) + "\n")
expect_unknown("malformed: float field -> UNKNOWN",
               verdict("pl-f", fchain[0]["hash"]))
big = {"claim_id": "pl-g", "prev_hash": "GENESIS", "n": 2 ** 63}
write_pl_raw(json.dumps(dict(big, hash="ef" * 32)) + "\n")
expect_unknown("malformed: integer beyond i64 -> UNKNOWN",
               verdict("pl-g", "ef" * 32))
non_genesis = {"claim_id": "pl-h", "prev_hash": "SOMEWHERE",
               "kind": "verification"}
non_genesis["hash"] = court.pl_record_hash(non_genesis)
write_pl([non_genesis])
expect_unknown("malformed: non-GENESIS first prev_hash -> UNKNOWN",
               verdict("pl-h", non_genesis["hash"]))
write_pl_raw('["not", "an", "object"]\n')
expect_unknown("malformed: non-object record -> UNKNOWN",
               verdict("pl-2", chain[1]["hash"]))
write_pl_raw('{"claim_id": "pl-x", "prev_hash": "GENESIS"}\n')  # no hash
expect_unknown("malformed: missing hash -> UNKNOWN",
               verdict("pl-x", "00" * 32))
# pathological nesting must fail closed (UNKNOWN), never crash the court
for depth in (800, 5000):
    write_pl_raw('{"claim_id": "pl-deep", "prev_hash": "GENESIS", '
                 '"hash": "%s", "n": %s%s}\n'
                 % ("aa" * 32, "[" * depth, "]" * depth))
    expect_unknown(f"malformed: nesting depth {depth} -> UNKNOWN",
                   verdict("pl-deep", "aa" * 32))
write_pl_raw('{"claim_id": "pl-s", "prev_hash": "GENESIS", '
             '"hash": "%s", "s": "\\ud800"}\n' % ("bb" * 32))
expect_unknown("malformed: lone surrogate -> UNKNOWN",
               verdict("pl-s", "bb" * 32))
write_pl_raw('{"claim_id": "pl-nd", "prev_hash": "GENESIS", '
             '"hash": "%s", "o": {"k": 1, "k": 2}}\n' % ("cc" * 32))
expect_unknown("malformed: nested duplicate keys -> UNKNOWN",
               verdict("pl-nd", "cc" * 32))

# --- missing: UNKNOWN, never ESTABLISHED ---
court.PL_LEDGER_PATH.unlink(missing_ok=True)
expect_unknown("missing: no PL file -> UNKNOWN",
               verdict("pl-2", chain[1]["hash"]))
write_pl_raw("")
expect_unknown("missing: empty PL file -> UNKNOWN",
               verdict("pl-2", chain[1]["hash"]))
write_pl(chain)
r = court.request_completion_review("fb-claim", {})
expect_unknown("missing: no evidence -> UNKNOWN", r)
r = verdict("pl-2", chain[1]["hash"].upper())
expect_unknown("missing: evidence_hash case-flipped -> UNKNOWN", r)
r = verdict("pl-2", chain[1]["hash"][:63])
expect_unknown("missing: evidence_hash truncated -> UNKNOWN", r)
r = verdict("pl-absent", chain[1]["hash"])
expect_unknown("missing: receipt claim_id absent from PL -> UNKNOWN", r)

# --- cache: same-size tamper must not serve a stale verified index ---
write_pl(chain)
check("cache: honest chain ESTABLISHED before tamper",
      verdict("pl-2", chain[1]["hash"])["verdict"] == "ESTABLISHED")
tampered = [dict(chain[0]), dict(chain[1], result="fail")]  # same length
write_pl(tampered)
expect_unknown("cache: same-size tamper -> UNKNOWN (no stale index)",
               verdict("pl-2", chain[1]["hash"]))
write_pl(chain)
check("cache: restored honest chain ESTABLISHED again",
      verdict("pl-2", chain[1]["hash"])["verdict"] == "ESTABLISHED")

# --- real ledger, read-only: the spec must verify production records ---
real = Path("/home/hatch/workspace/proof-ledger/ledger.jsonl")
if real.exists():
    court.PL_LEDGER_PATH = real
    idx = court._pl_receipt_index()
    n_lines = sum(1 for l in real.read_text().splitlines() if l.strip())
    check("real PL: full chain verifies under canonical spec",
          idx is not None and len(idx) >= 1,
          f"records={n_lines} indexed={len(idx) if idx else 0}")
else:
    check("real PL: full chain verifies under canonical spec", False,
          "real ledger missing")

print()
n_pass = sum(1 for s, _ in results if s == PASS)
print(f"{n_pass}/{len(results)} court PL forgery regression tests pass")
sys.exit(0 if n_pass == len(results) else 1)
