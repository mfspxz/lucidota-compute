"""
Crash recovery for the compute stack — war-001-recovery.

Closes the court's RECOVERY gate. This module contains procedures, not
promises: every procedure here has a proof in recovery_tests.py.

Failure model: the process can die at any instruction boundary
(SIGKILL, power loss, OOM). The disk state left behind must be either
valid or detectably invalid, and every detectably-invalid state must
have a deterministic repair.

Procedures:

1. recover_chained_log(path)
   Torn-write repair for hash-chained JSONL logs (executions.jsonl,
   falsification.jsonl). Finds the longest prefix that chain-verifies,
   truncates everything after the first bad line, and reports exactly
   what was lost. The next append_chained() re-anchors automatically
   (it walks backwards to the last valid chained head).

2. Queue drain crash safety (implemented in queue.drain, proven here).
   drain() reuses an existing open dispatch for a task instead of
   creating a duplicate: a crash between create_dispatch() and mark()
   leaves the task "queued" with a dispatch record, and re-drain picks
   up the same dispatch_id. Invariant: no task is ever marked
   "dispatched" without a dispatch record in dispatches.jsonl.

3. Budget lock release.
   budget.budget_lock() is an fcntl(2) exclusive lock. The kernel
   releases flock locks on process death — even SIGKILL. Proven in
   recovery_tests.py: lock in a child, kill -9 it, re-acquire succeeds.

4. recover_dispatches(now=None, stale_hours=24)
   Post-crash dispatch triage. reconcile() is idempotent: "expired" and
   "stale_flagged" events make re-runs no-ops, so crashing mid-reconcile
   is safe — just run it again. Past-deadline dispatches are expired and
   filed as HIGH falsifications (once); stale ones flagged MEDIUM (once).

5. check_all()
   Read-only health scan: chain validity of every chained log, seal
   status of trust files, open-dispatch counts. Machine-readable report
   for the war-room dashboard. Mutates nothing.

What recovery does NOT do:
  - It never invents data. Truncated records are reported as lost, not
    reconstructed.
  - It never silently repairs. Every repair returns a report naming
    exactly what was removed and why.
  - A hash chain cannot salvage records after a corrupted middle line:
    the suffix is cryptographically unverifiable and is dropped loudly.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

CDIR = Path(__file__).resolve().parent
sys.path.insert(0, str(CDIR))

import integrity


def recover_chained_log(path: str | Path) -> dict:
    """Repair a hash-chained JSONL log after a torn write or crash.

    Finds the longest leading prefix that chain-verifies and truncates
    everything from the first bad line onward. Returns a report:
      {path, lines_before, lines_after, truncated_lines, lost_bytes,
       chain_ok_after, head, note}

    Loud about loss: truncated content is reported, never hidden. If the
    file already verifies, nothing is touched (truncated_lines=0).
    """
    path = Path(path)
    report: dict = {"path": str(path)}
    chunks = integrity._read_chunks(path)
    report["lines_before"] = len(chunks)
    ok, bad = integrity.verify_chain(path)
    if ok:
        report.update({
            "truncated_lines": 0, "lost_bytes": 0,
            "lines_after": len(chunks), "chain_ok_after": True,
            "head": integrity.chain_info(path)["head"],
            "note": "chain already valid; nothing truncated",
        })
        return report
    # bad is the 1-based line number of the first bad record; every line
    # before it verified. Keep chunks[:bad-1].
    keep = chunks[:bad - 1]
    lost_bytes = sum(len(c) + 1 for c in chunks[bad - 1:])
    with open(path, "wb") as f:
        for c in keep:
            f.write(c + b"\n")
    ok_after, bad_after = integrity.verify_chain(path)
    report.update({
        "truncated_lines": len(chunks) - len(keep),
        "lost_bytes": lost_bytes,
        "lines_after": len(keep),
        "first_bad_line_was": bad,
        "chain_ok_after": ok_after,
        "head": integrity.chain_info(path)["head"],
        "note": ("truncated to longest verifiable prefix; "
                 "suffix was cryptographically unverifiable and is dropped"),
    })
    if not ok_after:
        report["note"] += " — WARNING: prefix still does not verify"
    return report


def recover_dispatches(now: float | None = None,
                       stale_hours: float = 24) -> dict:
    """Post-crash dispatch triage.

    Runs dispatch.reconcile(), which is idempotent by construction:
    "expired" / "stale_flagged" events are folded into state, so a crash
    mid-reconcile just means running it again. Each dispatch is expired
    or flagged at most once — no double-filing of falsifications.
    Returns reconcile's report.
    """
    import dispatch
    return dispatch.reconcile(now=now, stale_hours=stale_hours)


def reanchor_suffix(path: str | Path, reason: str,
                    authorized_by: str) -> dict:
    """Re-anchor a chain whose GENESIS/prefix bytes changed under it.

    When it is legitimate: an AUTHORIZED bulk migration reformatted or
    reordered the prefix lines after chaining began (e.g. operator triage
    scripts rewriting status fields). The chain correctly flags this as a
    break — the bytes it anchored on are gone.

    When it is NOT legitimate: content tampering. This function cannot
    distinguish the two; that is why reason and authorized_by are
    MANDATORY and why the re-anchor is itself recorded as a chained
    repair record (auditable, never silent). Re-anchoring without a
    logged reason is just forging a chain.

    Procedure (under the file lock):
      1. verify_chain -> (ok, bad). If ok, no-op.
      2. From line bad-1 to end: recompute _seq, _prev_hash, _record_hash
         over the CURRENT bytes. Record content is preserved byte-wise
         except for the three chain fields.
      3. Append a chained repair record documenting the re-anchor
         (reason, authorized_by, old/new heads).
      4. verify_chain must then return (True, -1).

    Returns a report. Raises ValueError if reason/authorized_by are empty.
    """
    if not reason or not authorized_by:
        raise ValueError(
            "reanchor_suffix requires a logged reason and authorized_by — "
            "a re-anchor without attribution is chain forgery")
    path = Path(path)
    lock = integrity._locked(path)
    try:
        chunks = integrity._read_chunks(path)
        ok, bad = integrity.verify_chain(path)
        if ok:
            return {"path": str(path), "reanchored": False,
                    "note": "chain already valid; nothing to do"}
        # Capture old heads for the audit record.
        old_heads = []
        for c in chunks[bad - 1:]:
            try:
                old_heads.append(json.loads(c.decode("utf-8")).get(
                    "_record_hash"))
            except Exception:
                old_heads.append(None)
        # Seed prev from the last valid chained record before the break
        # (lines before `bad` verified, so its head is trustworthy).
        prev = None
        for c in reversed(chunks[:bad - 1]):
            try:
                tail = json.loads(c.decode("utf-8"))
            except Exception:
                continue
            if isinstance(tail, dict) and tail.get("_record_hash"):
                prev = tail["_record_hash"]
                break
        new_lines = []
        for i in range(bad - 1, len(chunks)):
            rec = json.loads(chunks[i].decode("utf-8"))
            if not isinstance(rec, dict):
                raise ValueError(
                    f"cannot re-anchor line {i + 1}: not a JSON object")
            expected_prev = (integrity._genesis_prev(chunks[:i])
                              if prev is None else prev)
            rec["_seq"] = i
            rec["_prev_hash"] = expected_prev
            rec["_record_hash"] = integrity._record_hash(
                expected_prev, i, rec)
            prev = rec["_record_hash"]
            new_lines.append(integrity._canonical(rec).encode("utf-8"))
        # Rewrite the suffix in place (prefix bytes untouched).
        with open(path, "wb") as f:
            for c in chunks[:bad - 1]:
                f.write(c + b"\n")
            for c in new_lines:
                f.write(c + b"\n")
        # Append the repair record directly (not via append_chained: we
        # already hold the file lock, and flock does not nest — a second
        # LOCK_EX on the same path from this process would deadlock).
        repair = {
            "repair": "reanchor_suffix",
            "reason": reason,
            "authorized_by": authorized_by,
            "first_bad_line_was": bad,
            "old_heads": old_heads,
            "new_head": prev,
            "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        }
        repair["_seq"] = len(chunks)
        repair["_prev_hash"] = prev
        repair["_record_hash"] = integrity._record_hash(
            prev, len(chunks), repair)
        with open(path, "ab") as f:
            f.write(integrity._canonical(repair).encode("utf-8") + b"\n")
        ok_after, bad_after = integrity.verify_chain(path)
        return {
            "path": str(path), "reanchored": True,
            "lines_reanchored": len(new_lines),
            "first_bad_line_was": bad,
            "repair_record_seq": repair["_seq"],
            "chain_ok_after": ok_after,
            "note": ("suffix re-anchored on current prefix bytes; "
                     "repair logged as a chained record — auditable"),
        }
    finally:
        lock.close()


def open_dispatch_for(task_id: str) -> str | None:
    """Find a non-terminal dispatch already created for a task.

    Used by queue.drain() for crash idempotency: if a previous drain died
    between create_dispatch() and mark(), the dispatch record exists while
    the task is still "queued". Re-drain reuses it instead of minting a
    duplicate.
    """
    import dispatch
    for s in dispatch._fold_state().values():
        if (s.get("task_id") == task_id
                and s.get("status") in ("dispatched", "executing")):
            return s["dispatch_id"]
    return None


def check_all() -> dict:
    """Read-only health scan of the recovery-relevant state.

    Mutates nothing. Returns:
      {at, chains: {name: {ok, records, chained, first_bad_line}},
       seals: {name: {ok, reason}},
       dispatches: {open, expired_unreconciled, stale_unflagged}}
    """
    report: dict = {"at": time.strftime("%Y-%m-%dT%H:%M:%SZ",
                                        time.gmtime())}
    chains = {}
    for name in integrity.CHAINED_LOGS:
        info = integrity.chain_info(integrity.TRUST_FILES[name])
        chains[name] = {
            "ok": info["ok"], "records": info["records"],
            "chained": info["chained"],
            "first_bad_line": info["first_bad_line"],
        }
    report["chains"] = chains
    seals = {}
    for name in ("registry", "capability"):
        ok, detail = integrity.verify_seal(integrity.TRUST_FILES[name])
        seals[name] = {"ok": ok, "reason": detail.get("reason")}
    report["seals"] = seals
    import dispatch
    now = time.time()
    state = dispatch._fold_state()
    open_ds = [s for s in state.values()
               if s["status"] in ("dispatched", "executing")]
    report["dispatches"] = {
        "open": len(open_ds),
        "past_deadline": sum(1 for s in open_ds if now > s["deadline"]),
        "stale_unflagged": sum(
            1 for s in open_ds
            if (now - s["dispatched_at"] > 24 * 3600
                and not s.get("stale_flagged"))),
    }
    report["healthy"] = (
        all(c["ok"] for c in chains.values())
        and all(s["ok"] for s in seals.values())
        and report["dispatches"]["past_deadline"] == 0)
    return report


if __name__ == "__main__":
    print(json.dumps(check_all(), indent=1))
