"""
Integrity tests — falsification RT-C1 regression suite.

Every test here exists because the red team proved the trust files had
zero integrity. If any of these fail, the chain/seal is broken.

Run: python3 integrity_tests.py
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

CDIR = Path(__file__).resolve().parent
sys.path.insert(0, str(CDIR))

import integrity
from integrity import (append_chained, chain_info, content_hash, seal,
                       verify_chain, verify_receipt, verify_seal)

PASS, FAIL = "PASS", "FAIL"
results: list[tuple[str, str, str]] = []


def check(name: str, cond: bool, detail=""):
    results.append((PASS if cond else FAIL, name, str(detail)[:100]))
    print(f"[{PASS if cond else FAIL}] {name}"
          + (f" — {str(detail)[:80]}" if detail else ""))


def fresh_tmp(suffix=".jsonl") -> Path:
    f = tempfile.NamedTemporaryFile(delete=False, suffix=suffix)
    f.close()
    p = Path(f.name)
    p.unlink()  # start nonexistent; append_chained must handle it
    return p


# 1 — chain roundtrip on a fresh log.
p = fresh_tmp()
for i in range(5):
    append_chained(p, {"i": i, "msg": f"rec-{i}"})
ok, bad = verify_chain(p)
check("chain roundtrip verifies", ok and bad == -1, f"ok={ok} bad={bad}")

# 2 — chain survives append across processes (acceptance c).
p2 = fresh_tmp()
append_chained(p2, {"src": "proc-A", "n": 0})
append_chained(p2, {"src": "proc-A", "n": 1})
r = subprocess.run(
    [sys.executable, "-c",
     "import sys; sys.path.insert(0, %r);"
     "from integrity import append_chained;"
     "append_chained(%r, {'src': 'proc-B', 'n': 2});"
     "append_chained(%r, {'src': 'proc-B', 'n': 3})" % (str(CDIR), str(p2), str(p2))],
    capture_output=True, text=True)
seqs = [json.loads(l)["_seq"] for l in p2.read_text().splitlines()]
ok, bad = verify_chain(p2)
check("cross-process append chains", r.returncode == 0 and ok and seqs == [0, 1, 2, 3],
      f"rc={r.returncode} seqs={seqs} ok={ok}")

# 3 — one-byte tamper detected at the exact line (acceptance a).
p3 = fresh_tmp()
for i in range(5):
    append_chained(p3, {"i": i, "payload": "x" * 20})
lines = p3.read_text().splitlines()
lines[2] = lines[2].replace('"payload"', '"payloae"', 1)  # 1-byte flip, line 3
p3.write_text("\n".join(lines) + "\n")
ok, bad = verify_chain(p3)
check("one-byte tamper -> exact line", (not ok) and bad == 3, f"bad={bad}")

# 4 — tampering the legacy (unchained) prefix is caught via the anchor.
p4 = fresh_tmp()
with open(p4, "a") as f:
    f.write('{"legacy": 1}\n{"legacy": 2}\n')
for i in range(3):
    append_chained(p4, {"i": i})
lines = p4.read_text().splitlines()
lines[0] = '{"legacy": 9}'  # tamper legacy line 1
p4.write_text("\n".join(lines) + "\n")
ok, bad = verify_chain(p4)
check("legacy-prefix tamper detected", (not ok) and bad == 3, f"bad={bad}")

# 5 — unchained record smuggled in after chain start is rejected.
p5 = fresh_tmp()
append_chained(p5, {"i": 0})
append_chained(p5, {"i": 1})
with open(p5, "a") as f:
    f.write('{"smuggled": true}\n')
ok, bad = verify_chain(p5)
check("post-chain unchained record rejected", (not ok) and bad == 3, f"bad={bad}")

# 6 — seq tampering breaks the chain.
p6 = fresh_tmp()
for i in range(3):
    append_chained(p6, {"i": i})
recs = [json.loads(l) for l in p6.read_text().splitlines()]
recs[1]["_seq"] = 99
p6.write_text("\n".join(json.dumps(r) for r in recs) + "\n")
ok, bad = verify_chain(p6)
check("seq tamper detected", (not ok) and bad == 2, f"bad={bad}")

# 7 — seal roundtrip.
f7 = fresh_tmp(suffix=".json")
f7.write_text('{"a": 1}')
man = seal(f7)
ok, detail = verify_seal(f7)
check("seal roundtrip", ok, detail.get("reason"))

# 8 — modifying a sealed file fails verification (acceptance b).
f7.write_text('{"a": 2}')
ok, detail = verify_seal(f7)
check("sealed-file tamper fails", (not ok) and "modified" in detail.get("reason", ""),
      detail.get("reason"))

# 9 — truncation of a sealed chained log is detected.
p9 = fresh_tmp()
for i in range(4):
    append_chained(p9, {"i": i})
seal(p9)
lines = p9.read_text().splitlines()[:-1]  # drop last record
p9.write_text("\n".join(lines) + "\n")
ok, detail = verify_seal(p9)
check("truncation detected", (not ok), detail.get("reason"))

# 10 — seal the real trust files.
for name in ("registry", "capability"):
    sp = integrity.TRUST_FILES[name]
    seal(sp)
    ok, detail = verify_seal(sp)
    check(f"real file sealed: {name}", ok, detail.get("reason"))

# 11 — receipt binding: current hashes verify; stale receipt does not replay.
receipt = {"registry_hash": content_hash(integrity.TRUST_FILES["registry"]),
           "capability_hash": content_hash(integrity.TRUST_FILES["capability"])}
vr = verify_receipt(receipt)
check("receipt binds to sealed files",
      vr["replayable"] and vr["sealed_ok"], str(vr["replayable"]))
stale = dict(receipt, registry_hash="deadbeefdeadbeef")
vr2 = verify_receipt(stale)
check("stale receipt not replayable",
      vr2["sealed_ok"] and not vr2["replayable"]
      and not vr2["files"]["registry"]["hash_match"],
      str(vr2["files"]["registry"]["hash_match"]))

# 12 — ledger.record stays backward compatible and chains the real ledger.
import ledger as _ledger
from ledger import request_hash_for as _rhf
from contracts import Execution
# The test execution carries real identity (request_hash) so the test
# exercises the identity gate instead of tripping it.
ex = _ledger.record(Execution(
    source_id="local-subprocess", status="success",
    request_hash=_rhf("local-subprocess", "integrity-test-12"),
    configuration={"integrity_test": True},
    cost={"purpose": "integrity-test", "unit": "test"}))
ok, bad = verify_chain(_ledger.LEDGER_PATH)
check("ledger.record chains (sig compatible)",
      isinstance(ex, dict) and "_record_hash" in ex and ok and bad == -1,
      f"chained={'_record_hash' in ex} ledger_ok={ok}")

# 13 — empty / missing files verify cleanly.
pe = fresh_tmp()
pe.write_text("")
ok, bad = verify_chain(pe)
pm = fresh_tmp()  # nonexistent
ok2, bad2 = verify_chain(pm)
check("empty/missing files verify", ok and ok2 and bad == bad2 == -1)

# 14 — chain_info reports honestly.
info = chain_info(p5)
check("chain_info detail", info["chained"] == 2 and info["unchained"] == 1
      and not info["ok"] and info["first_bad_line"] == 3, str(info))

# 15 — XIMPL-1: _canonical emits raw UTF-8 (no \uXXXX escapes), matching the
# Rust reference. Byte-identical on ASCII input (existing chained data).
from integrity import _canonical
c = _canonical({"name": "café", "text": "日本語🎃"})
check("canonical raw UTF-8 (XIMPL-1)", "\\u" not in c and "café" in c, c[:60])
check("canonical ASCII-stable", _canonical({"a": 1}) == '{"a":1}')

# 16 — XIMPL-1 migration: a non-ASCII record chained under the OLD
# (ensure_ascii=True) canonicalization verifies under the migration-aware
# verifier. Regression for wave-28 (c206bfd broke 17 falsification records).
p_mig = fresh_tmp()
_orig_canonical = integrity._canonical
integrity._canonical = integrity._canonical_legacy
try:
    append_chained(p_mig, {"note": "em-dash — legacy"})
finally:
    integrity._canonical = _orig_canonical
ok, bad = verify_chain(p_mig)
check("legacy-canonical non-ASCII record verifies", ok and bad == -1,
      f"ok={ok} bad={bad}")
# Non-vacuity: the stored hash must genuinely differ from the NEW
# canonicalization, proving the fallback path (not the new one) accepted it.
rec = json.loads(p_mig.read_text().splitlines()[-1])
new_hash = integrity._record_hash(rec["_prev_hash"], rec["_seq"], rec)
check("legacy record hash differs from new canonical",
      new_hash != rec["_record_hash"])
# And a tampered legacy record still fails: the fallback is a second
# deterministic computation, not a bypass.
lines = p_mig.read_text().splitlines()
tampered = json.loads(lines[-1])
tampered["note"] = "forged — tampered"
lines[-1] = json.dumps(tampered, ensure_ascii=False)
p_mig.write_text("\n".join(lines) + "\n")
ok, bad = verify_chain(p_mig)
check("tampered legacy record rejected", not ok and bad == 1,
      f"ok={ok} bad={bad}")

# 16b — wave-38 canonical-audit-crossrepo: _canonical_legacy byte-pin.
# The pre-XIMPL-1 form (ensure_ascii=True) is explicitly allowed ONLY as the
# verify_chain migration fallback. This pin locks its exact bytes so any
# future drift in the legacy computation is caught loudly.
from integrity import _canonical_legacy
check("legacy canonical byte-pin",
      _canonical_legacy({"café": "日本語", "a": 1})
      == '{"a":1,"caf\\u00e9":"\\u65e5\\u672c\\u8a9e"}')

# 17 — wave-37 pl-chained-parity-decisions: the append_chained boundary
# enforces Rust-parity normalization. Floats are encoded to the LEDGER-FLOAT-1
# tagged form (no raw float ever reaches the hash input); integers outside
# the i64 interop range (PL-REQ-019/XIMPL-2) are rejected fail-closed.
p_pb = fresh_tmp()
rec_f = append_chained(p_pb, {"score": 0.9, "nested": {"x": [1.5, -0.0]},
                              "inf": float("inf")})
line_f = p_pb.read_text().splitlines()[-1]
parsed_f = json.loads(line_f)


def _has_float(o):
    if isinstance(o, float):
        return True
    if isinstance(o, dict):
        return any(_has_float(v) for v in o.values())
    if isinstance(o, list):
        return any(_has_float(v) for v in o)
    return False


check("append_chained encodes floats (no raw float on the wire)",
      '"$float"' in line_f and not _has_float(parsed_f), line_f[:80])
check("encoded float round-trips via _decode_floats",
      integrity._decode_floats({"$float": "0.9"}) == 0.9)
stripped = integrity._strip_meta(json.loads(line_f))
check("chained float record has no Python-float values",
      not any(isinstance(v, float) for v in json.dumps(stripped)),
      "")
ok, bad = verify_chain(p_pb)
check("float-encoded record verifies", ok and bad == -1, f"ok={ok} bad={bad}")

# i64 pin: in-range boundaries chain fine; out-of-range raises, nothing chained
p_pi = fresh_tmp()
append_chained(p_pi, {"i": 2**63 - 1, "j": -(2**63)})
check("i64 boundaries chain", True, "")
n_before = len(p_pi.read_text().splitlines())
for bad_int, label in [(2**63, "2^63"), (2**64 - 1, "u64max"),
                       (2**100, "2^100"), (-(2**63) - 1, "-2^63-1")]:
    try:
        append_chained(p_pi, {"i": bad_int})
        raised = False
    except ValueError:
        raised = True
    check(f"i64 pin rejects {label} fail-closed", raised, label)
n_after = len(p_pi.read_text().splitlines())
check("rejected int chained nothing", n_before == n_after,
      f"before={n_before} after={n_after}")
ok, bad = verify_chain(p_pi)
check("chain still verifies after pin rejections", ok and bad == -1,
      f"ok={ok} bad={bad}")
# nested out-of-range int also rejected
try:
    append_chained(p_pi, {"a": {"b": [1, 2**70]}})
    nested_raised = False
except ValueError:
    nested_raised = True
check("i64 pin rejects nested out-of-range int", nested_raised)
# bools are not ints for the pin (True == 1 is in-range anyway)
append_chained(p_pi, {"flag": True})
check("bool values chain fine under the pin", True)

# 18 — wave-39 atomic-append-parity: the NON-chained boundary
# (atomic_append_jsonl) enforces the same Rust-parity rules as append_chained.
from integrity import atomic_append_jsonl
p_ap = fresh_tmp()
written = atomic_append_jsonl(p_ap, {"score": 0.9, "nested": {"x": [1.5, -0.0]},
                                     "inf": float("inf"), "i": 42})
line_ap = p_ap.read_text().splitlines()[-1]
parsed_ap = json.loads(line_ap)
check("atomic_append encodes floats (no raw float on the wire)",
      '"$float"' in line_ap and not _has_float(parsed_ap), line_ap[:80])
check("atomic_append returns the normalized record as written",
      written.get("score") == {"$float": "0.9"}
      and written.get("nested") == {"x": [{"$float": "1.5"}, {"$float": "-0.0"}]},
      "")
check("atomic_append record decodes back to native floats",
      integrity._decode_floats(parsed_ap)["score"] == 0.9
      and integrity._decode_floats(parsed_ap)["nested"]["x"][0] == 1.5)
check("atomic_append legacy raw-float bytes still decode",
      integrity._decode_floats({"epoch": 1728000000.5})["epoch"] == 1728000000.5)
n_ap_before = len(p_ap.read_text().splitlines())
ap_rejected = 0
for bad_int in [2**63, 2**64 - 1, 2**100, -(2**63) - 1]:
    try:
        atomic_append_jsonl(p_ap, {"i": bad_int})
    except ValueError:
        ap_rejected += 1
check("atomic_append rejects out-of-i64 ints fail-closed (4/4)",
      ap_rejected == 4, f"rejected={ap_rejected}")
check("rejected int appended nothing",
      len(p_ap.read_text().splitlines()) == n_ap_before,
      f"lines={len(p_ap.read_text().splitlines())}")
check("atomic_append in-range i64 boundaries fine",
      atomic_append_jsonl(p_ap, {"a": 2**63 - 1, "b": -(2**63)})["a"] == 2**63 - 1)

print()
n_pass = sum(1 for r, _, _ in results if r == PASS)
print(f"{n_pass}/{len(results)} integrity tests pass")
sys.exit(0 if n_pass == len(results) else 1)
