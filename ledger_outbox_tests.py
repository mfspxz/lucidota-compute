"""Row 224: ledger atomic commit/outbox — no record-without-envelope.

Crash points simulated: intent-only (kill before chained append),
chained-only (pre-outbox split append), duplicate reconcile.
Isolated tmp paths. Run: python3 compute/ledger_outbox_tests.py
"""
from __future__ import annotations
import json, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import envelope as E, integrity, ledger
from contracts import Execution

_tmp = Path(tempfile.mkdtemp(prefix="ledger-outbox-"))
ledger.LEDGER_PATH = _tmp / "executions.jsonl"
ledger.ENVELOPES_PATH = _tmp / "envelopes.jsonl"
fails = []
def check(name, cond, detail=""):
    print(f"[{'PASS' if cond else 'FAIL'}] {name} {detail}")
    if not cond: fails.append(name)
def mkex(eid): return Execution(execution_id=eid, source_id="nvidia",
    request_hash="req-abc", status="success")
def recs(): return [json.loads(l) for l in ledger.LEDGER_PATH.read_text().splitlines() if l.strip()] if ledger.LEDGER_PATH.exists() else []
def envs(): return E.read_envelopes(ledger.ENVELOPES_PATH)

# Normal path: one record, one envelope, intent done.
ledger.record(mkex("ex-1"))
check("normal 1rec/1env", len(recs()) == 1 and len(envs()) == 1)
out = ledger.reconcile_outbox()
check("reconcile after normal is no-op", out == {"intents_completed":0,"records_chained":0,"envelopes_backfilled":0}, str(out))

# Crash after intent, before chained append.
ex2 = mkex("ex-2")
ledger._append_fsync(ledger._outbox_path(), json.dumps(
    {"execution_id":"ex-2","record":ex2.to_dict()}, sort_keys=True, default=str))
out = ledger.reconcile_outbox()
check("intent-only reconciled", out["records_chained"] == 1 and out["envelopes_backfilled"] == 1, str(out))
check("exactly one ex-2 record+envelope",
      sum(r["execution_id"]=="ex-2" for r in recs()) == 1 and
      sum(e["claim_id"]=="ex-2" for e in envs()) == 1)

# Pre-outbox split append: chained, no envelope, no intent.
integrity.append_chained(ledger.LEDGER_PATH, mkex("ex-3").to_dict())
out = ledger.reconcile_outbox()
check("chained-only backfilled", out["envelopes_backfilled"] == 1, str(out))

# Negative: duplicate reconcile never duplicates.
ledger.reconcile_outbox(); ledger.reconcile_outbox()
check("duplicate reconcile idempotent", len(recs()) == 3 and len(envs()) == 3,
      f"recs={len(recs())} envs={len(envs())}")
ok, detail = ledger.verify_envelopes()
check("envelope chain verifies with honest tier counts", ok, detail)

print("FAILURES:", fails or "none")
sys.exit(1 if fails else 0)
