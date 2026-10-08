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

print()
n_pass = sum(1 for r_, _, _ in results if r_ == PASS)
print(f"{n_pass}/{len(results)} ledger-float regression tests pass")
sys.exit(0 if n_pass == len(results) else 1)
