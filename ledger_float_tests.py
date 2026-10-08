"""
LEDGER-FLOAT-1 regression tests (2026-10-08).

The envelope spec forbids floats absolutely ("No floats, ever" — the
cross-implementation contract shared with the Rust reference), but
TaskFeatures carries float fields (precision_requirement, etc.) and
float values in extra/budget/cost. record() used to crash in
_emit_envelope with EnvelopeError on any float-bearing execution.

Policy under test (ADR-FLOAT-1): record() canonicalizes floats to
tagged strings {"$float": repr(f)} BEFORE chaining, so the chained
record and the envelope payload are identical. The envelope's own
_reject_floats remains as backstop.

Isolated: ledger.LEDGER_PATH and ledger.ENVELOPES_PATH are redirected
to tmp files. Nothing touches the real execution ledger.

Run: python3 compute/ledger_float_tests.py
"""
from __future__ import annotations

import json
import math
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import envelope as E
import ledger
from contracts import Execution, TaskFeatures

PASS, FAIL = "PASS", "FAIL"
results = []


def check(name: str, cond: bool, detail: str = ""):
    results.append((PASS if cond else FAIL, name, detail))
    print(f"[{PASS if cond else FAIL}] {name}"
          + (f" — {detail}" if detail else ""))
    if not cond:
        print(f"    DETAIL: {detail}")


_tmp = Path(tempfile.mkdtemp(prefix="ledger-float-rt-"))
ledger.LEDGER_PATH = _tmp / "executions.jsonl"
ledger.ENVELOPES_PATH = _tmp / "envelopes.jsonl"


def _mkex(**kw):
    tf = TaskFeatures(task_class="reasoning", **kw.pop("tf_kw", {}))
    return Execution(execution_id=kw.pop("execution_id", "ex-f1"),
                     source_id="nvidia", request_hash="req-abc",
                     task_features=tf, status="success", **kw)


# 1. Failing-first: the exact crash input from the finding no longer crashes.
try:
    rec1 = ledger.record(_mkex(execution_id="ex-float-crash",
                               tf_kw={"precision_requirement": 0.75,
                                      "extra": {"score": 0.9}}))
    check("FLOAT-1a float-bearing task_features record() does not crash",
          True, f"seq={rec1.get('_seq')}")
except Exception as e:  # noqa: BLE001
    check("FLOAT-1a float-bearing task_features record() does not crash",
          False, f"{type(e).__name__}: {e}")

# 2. Canonical encoding is exact: repr round-trips bit-identically.
tf2 = rec1.get("task_features", {})
check("FLOAT-1b precision_requirement tagged",
      tf2.get("precision_requirement") == {"$float": "0.75"},
      f"got={tf2.get('precision_requirement')!r}")
check("FLOAT-1c extra.score tagged",
      tf2.get("extra", {}).get("score") == {"$float": "0.9"},
      f"got={tf2.get('extra', {}).get('score')!r}")
check("FLOAT-1d decode restores exact float",
      ledger._decode_floats(tf2)["precision_requirement"] == 0.75
      and ledger._decode_floats(tf2)["extra"]["score"] == 0.9)

# 3. Nested/arbitrary nesting incl. lists and deep dicts.
rec3 = ledger.record(_mkex(
    execution_id="ex-float-nest",
    tf_kw={"extra": {"deep": {"vals": [1.5, 2.25]}, "budget": {"cap": 1e300}}}))
tf3 = rec3["task_features"]["extra"]
check("FLOAT-1e nested list floats tagged",
      tf3["deep"]["vals"] == [{"$float": "1.5"}, {"$float": "2.25"}])
check("FLOAT-1f large float exact",
      ledger._decode_floats(tf3)["budget"]["cap"] == 1e300)

# 4. NaN / inf: deterministic encoding, decodable.
rec4 = ledger.record(_mkex(
    execution_id="ex-float-special",
    tf_kw={"precision_requirement": float("nan"),
           "extra": {"pos": float("inf"), "neg": float("-inf")}}))
tf4 = rec4["task_features"]
dec4 = ledger._decode_floats(tf4)
check("FLOAT-1g nan/inf encode deterministically",
      tf4["precision_requirement"] == {"$float": "nan"}
      and tf4["extra"]["pos"] == {"$float": "inf"}
      and tf4["extra"]["neg"] == {"$float": "-inf"})
check("FLOAT-1h nan/inf decode",
      math.isnan(dec4["precision_requirement"])
      and dec4["extra"]["pos"] == float("inf")
      and dec4["extra"]["neg"] == float("-inf"))

# 5. Non-floats pass through untouched — ints, bools, strings, None.
rec5 = ledger.record(_mkex(
    execution_id="ex-float-passthru",
    tf_kw={"input_size": 7, "statefulness": True,
           "extra": {"s": "0.75", "n": None, "b": False}}))
tf5 = rec5["task_features"]
check("FLOAT-1i int/bool/str/None untouched",
      tf5["input_size"] == 7 and tf5["statefulness"] is True
      and tf5["extra"] == {"s": "0.75", "n": None, "b": False},
      f"got extra={tf5['extra']!r}")
check("FLOAT-1j bare '0.75' string NOT confused with float tag",
      isinstance(tf5["extra"]["s"], str))

# 6. Defense in depth: a raw float reaching envelope.canonical still raises.
try:
    E.canonical({"x": 0.5})
    check("FLOAT-1k envelope backstop still rejects raw floats", False,
          "no raise")
except E.EnvelopeError:
    check("FLOAT-1k envelope backstop still rejects raw floats", True)

# 7. Chained record and envelope payload are the same object graph —
#    payload_hash covers exactly what the ledger holds.
envs = E.read_envelopes(ledger.ENVELOPES_PATH)
chained = [json.loads(l) for l in open(ledger.LEDGER_PATH)]
check("FLOAT-1l chained record == envelope payload",
      envs[-1]["payload"] == chained[-1],
      "payload diverges from chained record")

# 8. Envelope chain still verifies with float-bearing records in it.
ok, detail = ledger.verify_envelopes()
check("FLOAT-1m envelope chain verifies after float records", ok, detail)

# 9. No-task_features executions still record (no regression on hot path).
rec9 = ledger.record(Execution(execution_id="ex-float-plain",
                               source_id="nvidia", request_hash="req-xyz",
                               status="success"))
check("FLOAT-1n plain execution unaffected",
      rec9["task_features"] is None and rec9["status"] == "success")

# 10. NIH-FIND-3 (2026-10-08): $float tag-collision guard on the decode
#     side. A {"$float": s} dict decodes only when s is the exact repr()
#     form _encode_floats would have emitted; anything else raises
#     FloatTagError fail-closed instead of guessing.

# 10a. Non-float strings raise FloatTagError (not a bare ValueError).
try:
    ledger._decode_floats({"$float": "not-a-float"})
    check("FLOAT-3a garbage string raises FloatTagError", False, "no raise")
except ledger.FloatTagError:
    check("FLOAT-3a garbage string raises FloatTagError", True)
except Exception as e:  # noqa: BLE001
    check("FLOAT-3a garbage string raises FloatTagError", False,
          f"wrong exception: {type(e).__name__}")

# 10b. float-parseable but non-repr-form strings raise (repr() never
#     emits these, so they cannot be legitimate encodings).
for bad in ("  3.5 ", "1e3", "+3.5", "1_000", "0x10"):
    try:
        ledger._decode_floats({"$float": bad})
        check(f"FLOAT-3b non-repr-form {bad!r} raises", False, "no raise")
    except ledger.FloatTagError:
        check(f"FLOAT-3b non-repr-form {bad!r} raises", True)

# 10c. Legitimate repr-form encodings still decode exactly (incl. nan/inf
#     and negative zero — all verified round-trips from _encode_floats).
_rt_vals = [0.75, 1e300, -0.0, float("nan"), float("inf"), float("-inf")]
_rt_ok = True
for v in _rt_vals:
    got = ledger._decode_floats(ledger._encode_floats(v))
    _rt_ok &= (got == v) or (math.isnan(got) and math.isnan(v))
check("FLOAT-3c legit encodings decode exactly", _rt_ok,
      "round-trip broken")

# 10d. Encode→decode round-trip is intact for nested payloads.
nested = {"extra": {"score": 0.9}, "budget": {"cap": 1e300}}
check("FLOAT-3d nested round-trip intact",
      ledger._decode_floats(ledger._encode_floats(nested)) == nested)

# 10e. Non-triggering shapes still pass through untouched.
check("FLOAT-3e multi-key dict not treated as tag",
      ledger._decode_floats({"$float": "x", "other": 1})
      == {"$float": "x", "other": 1})
check("FLOAT-3f non-str tag value passes through",
      ledger._decode_floats({"$float": 3.5}) == {"$float": 3.5})
check("FLOAT-3g FloatTagError is a ValueError subclass",
      issubclass(ledger.FloatTagError, ValueError))

print()
n_pass = sum(1 for r_, _, _ in results if r_ == PASS)
print(f"{n_pass}/{len(results)} ledger-float regression tests pass")
sys.exit(0 if n_pass == len(results) else 1)
