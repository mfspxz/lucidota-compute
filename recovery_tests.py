"""
Recovery tests — war-001-recovery.

Closes the court's RECOVERY gate for the compute stack. Every procedure
in recovery.py is proven here by simulated crash, not by assertion of
intent. Kill points:

1. SIGKILL during queue.drain()        -> no orphan dispatched rows,
                                          re-drain idempotent (no dupes)
2. Torn write during ledger append     -> chain detects, recovery truncates
                                          to longest valid prefix, chain
                                          continues
3. SIGKILL during budget check->execute -> fcntl lock released by kernel,
                                          re-acquire succeeds
4. Corrupt tail on a chained log       -> recovery drops the suffix loudly,
                                          chain valid again
5. Crash with open dispatches          -> reconcile expires/flags once,
                                          no double-filing

Isolation: every test runs against temp files via monkeypatched module
constants. The live trust files are NEVER written by these tests
(check_all's read-only scan is the only live-file contact).

Run: python3 recovery_tests.py
"""
from __future__ import annotations

import fcntl
import json
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from types import SimpleNamespace

CDIR = Path(__file__).resolve().parent
sys.path.insert(0, str(CDIR))

import integrity
import recovery
import queue as Q
import dispatch as D
import court
import budget

PASS, FAIL = "PASS", "FAIL"
results: list[tuple[str, str, str]] = []


def check(name: str, cond: bool, detail=""):
    results.append((PASS if cond else FAIL, name, str(detail)[:100]))
    print(f"[{PASS if cond else FAIL}] {name}"
          + (f" — {str(detail)[:80]}" if detail else ""))


def fresh_dir() -> Path:
    return Path(tempfile.mkdtemp(prefix="war001-rec-"))


def patch(obj, name, value):
    """Monkeypatch obj.name = value; returns a restore closure."""
    old = getattr(obj, name)
    setattr(obj, name, value)
    return lambda: setattr(obj, name, old)


# ---------------------------------------------------------------- 1. drain

def _fake_governor():
    import governor as _g

    def fake_govern(task, proposer=None, **kw):
        d = SimpleNamespace(
            chosen_source="local/local-subprocess@test",
            strategy="single", reason="recovery-test decision",
            task_features=task, decision_hash="dec-test",
            feasible_sources=["local/local-subprocess@test"],
            infeasible={},
            predicted_success=None, expected_utility=None)
        return {"decision": d, "receipt": {"decision_hash": "dec-test"},
                "governance": {}}

    return patch(_g, "govern", fake_govern)


def test_drain_crash_idempotent():
    tmp = fresh_dir()
    restores = [
        patch(Q, "QUEUE_PATH", tmp / "queue.jsonl"),
        patch(D, "DISPATCHES_PATH", tmp / "dispatches.jsonl"),
        patch(court, "FALSIFICATION_LEDGER", tmp / "falsification.jsonl"),
        _fake_governor(),
    ]
    try:
        t1 = Q.add("objective one", priority="P1")
        t2 = Q.add("objective two", priority="P2")

        # Crash between create_dispatch() and mark(): first mark() raises.
        calls = {"n": 0}
        real_mark = Q.mark

        def crashing_mark(task_id, status="", decision_hash=""):
            calls["n"] += 1
            if calls["n"] == 1:
                raise RuntimeError("simulated SIGKILL mid-drain")
            return real_mark(task_id, status, decision_hash)

        Q.mark = crashing_mark
        crashed = False
        try:
            Q.drain(None)
        except RuntimeError as e:
            crashed = "SIGKILL" in str(e)
        finally:
            Q.mark = real_mark
        check("drain crash simulated", crashed)

        # Invariant DURING the crash window: no row is "dispatched"
        # without a dispatch record. (The crashed task is still queued;
        # its dispatch record already exists.)
        rows = {r["task_id"]: r for r in Q._load()}
        state = D._fold_state()
        orphans = [tid for tid, r in rows.items()
                   if r["status"] == "dispatched"
                   and not any(s["task_id"] == tid for s in state.values())]
        check("no orphan dispatched rows after crash", orphans == [],
              f"orphans={orphans}")
        dispatches_for_t1 = [s for s in state.values()
                             if s["task_id"] == t1["task_id"]]
        check("dispatch record survived the crash",
              len(dispatches_for_t1) == 1,
              f"records={len(dispatches_for_t1)}")

        # Re-drain must NOT create a duplicate dispatch for t1.
        done = Q.drain(None)
        check("re-drain completes", len(done) == 2)
        events = D._load_events()
        for tid in (t1["task_id"], t2["task_id"]):
            n = sum(1 for e in events
                    if e["event"] == "dispatched" and e["task_id"] == tid)
            check(f"exactly one dispatch for {tid[:14]}", n == 1, f"n={n}")

        rows = {r["task_id"]: r for r in Q._load()}
        ok = all(rows[tid]["status"] == "dispatched"
                 and rows[tid].get("dispatch_id")
                 and D.get_dispatch(rows[tid]["dispatch_id"]) is not None
                 for tid in (t1["task_id"], t2["task_id"]))
        check("dispatched rows all carry resolvable dispatch_id", ok)

        # Third drain is a no-op: idempotent at rest.
        check("drain at rest is no-op", Q.drain(None) == [])
    finally:
        for r in restores:
            r()


# ---------------------------------------------------------------- 2+4. chain

def test_torn_write_recovery():
    tmp = fresh_dir()
    log = tmp / "executions.jsonl"
    for i in range(3):
        integrity.append_chained(log, {"op": f"op-{i}"})
    # Simulate SIGKILL mid-append: partial line, no trailing newline.
    with open(log, "ab") as f:
        f.write(b'{"_seq": 3, "_prev_hash": "dea')
    ok, bad = integrity.verify_chain(log)
    check("torn write detected at line 4", (ok, bad) == (False, 4),
          f"got {(ok, bad)}")
    rep = recovery.recover_chained_log(log)
    check("recovery truncates exactly the torn line",
          rep["truncated_lines"] == 1 and rep["lines_after"] == 3,
          str({k: rep[k] for k in ("truncated_lines", "lines_after")}))
    check("chain valid after recovery", rep["chain_ok_after"] is True)
    check("loss reported loudly", rep["lost_bytes"] > 0,
          f"lost_bytes={rep['lost_bytes']}")
    # Chain continues after recovery.
    rec = integrity.append_chained(log, {"op": "op-3"})
    check("append re-anchors at seq 3", rec["_seq"] == 3)
    ok2, _ = integrity.verify_chain(log)
    check("chain valid after re-anchor", ok2)


def test_corrupt_tail_recovery():
    tmp = fresh_dir()
    log = tmp / "executions.jsonl"
    # Legacy unchained prefix + chained records (genesis handling).
    with open(log, "w") as f:
        f.write('{"legacy": 1}\n{"legacy": 2}\n')
    for i in range(5):
        integrity.append_chained(log, {"op": f"op-{i}"})
    with open(log, "ab") as f:
        f.write(b"\x00\xff binary garbage\n")
        f.write(b'{"incomplete": true\n')
    ok, bad = integrity.verify_chain(log)
    check("corrupt tail detected", ok is False and bad == 8,
          f"got {(ok, bad)}")
    rep = recovery.recover_chained_log(log)
    check("corrupt tail dropped loudly",
          rep["truncated_lines"] == 2 and rep["chain_ok_after"] is True,
          f"truncated={rep['truncated_lines']}")
    info = integrity.chain_info(log)
    check("5 chained records preserved", info["chained"] == 5,
          f"chained={info['chained']}")
    # A healthy file is a no-op.
    rep2 = recovery.recover_chained_log(log)
    check("healthy file untouched", rep2["truncated_lines"] == 0)


def test_midchain_corruption_drops_suffix_loudly():
    # A corrupted MIDDLE line cannot be salvaged: the suffix is
    # cryptographically unverifiable. Recovery must say so loudly.
    tmp = fresh_dir()
    log = tmp / "log.jsonl"
    for i in range(6):
        integrity.append_chained(log, {"op": f"op-{i}"})
    lines = (log.read_bytes().split(b"\n"))
    lines[3] = b'{"_seq": 3, "_prev_hash": "tampered", "_record_hash": "x"}'
    log.write_bytes(b"\n".join(l for l in lines if l) + b"\n")
    rep = recovery.recover_chained_log(log)
    check("mid-chain tamper drops suffix",
          rep["lines_after"] == 3 and rep["chain_ok_after"] is True,
          f"kept={rep['lines_after']}")
    check("suffix loss reported",
          rep["truncated_lines"] == 3 and "unverifiable" in rep["note"])


# ---------------------------------------------------------------- 3. lock

def test_lock_released_on_sigkill():
    tmp = fresh_dir()
    lock_path = tmp / "budget.lock"
    restore = patch(budget, "COMPUTE_DIR", tmp)
    try:
        child_code = (
            "import fcntl, sys, time\n"
            f"fh = open({str(lock_path)!r}, 'w')\n"
            "fcntl.flock(fh, fcntl.LOCK_EX)\n"
            "time.sleep(60)\n")
        p = subprocess.Popen([sys.executable, "-c", child_code])
        try:
            # Wait until the child actually holds the lock.
            held = False
            for _ in range(100):
                try:
                    fh = open(lock_path, "w")
                    fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    fh.close()
                except BlockingIOError:
                    held = True
                    break
                time.sleep(0.05)
            check("child acquired the lock", held)
            # SIGKILL: no cleanup handlers run.
            p.kill()
            p.wait(timeout=10)
            # The kernel must have released the flock: non-blocking
            # acquire succeeds immediately.
            fh2 = open(lock_path, "w")
            try:
                fcntl.flock(fh2, fcntl.LOCK_EX | fcntl.LOCK_NB)
                reacquired = True
            except BlockingIOError:
                reacquired = False
            finally:
                try:
                    fcntl.flock(fh2, fcntl.LOCK_UN)
                except Exception:
                    pass
                fh2.close()
            check("lock re-acquired after SIGKILL", reacquired)
        finally:
            if p.poll() is None:
                p.kill()
                p.wait()
        # Normal path still works.
        fh3 = budget.budget_lock()
        fh3.close()
        check("budget_lock normal acquire/release", True)
    finally:
        restore()


# ---------------------------------------------------------------- 5. reconcile

def test_reconcile_after_crash():
    tmp = fresh_dir()
    restores = [
        patch(D, "DISPATCHES_PATH", tmp / "dispatches.jsonl"),
        patch(court, "FALSIFICATION_LEDGER", tmp / "falsification.jsonl"),
    ]
    try:
        d = SimpleNamespace(decision_hash="dec-x", chosen_source="src")
        a = D.create_dispatch(d, task_id="task-A", deadline_seconds=3600)
        b = D.create_dispatch(d, task_id="task-B", deadline_seconds=3600)
        # Crash: nobody completes. Two hours later, reconcile.
        t1 = time.time() + 7200
        rep = recovery.recover_dispatches(now=t1)
        check("both expired after crash",
              sorted(rep["expired"]) == sorted([a.dispatch_id, b.dispatch_id]),
              str(rep["expired"]))
        st = D._fold_state()
        check("statuses are expired",
              all(st[did]["status"] == "expired" for did in rep["expired"]))

        def filed_ids():
            ids = []
            p = tmp / "falsification.jsonl"
            if p.exists():
                for line in p.read_text().splitlines():
                    try:
                        ids.append(json.loads(line)["attack_id"])
                    except Exception:
                        pass
            return ids

        n1 = len(filed_ids())
        check("falsifications filed once per dispatch", n1 == 2, f"n={n1}")
        # Second reconcile: no double-filing (idempotent).
        rep2 = recovery.recover_dispatches(now=t1 + 1)
        check("re-reconcile files nothing new",
              len(filed_ids()) == n1 and rep2["expired"] == [],
              f"expired={rep2['expired']}")

        # Stale (not past deadline, but old and uncompleted).
        c = D.create_dispatch(d, task_id="task-C",
                              deadline_seconds=7 * 24 * 3600)
        rep3 = recovery.recover_dispatches(
            now=time.time() + 25 * 3600, stale_hours=24)
        check("stale dispatch flagged",
              rep3["stale_flagged"] == [c.dispatch_id])
        n3 = len(filed_ids())
        check("stale filed as MEDIUM once", n3 == n1 + 1, f"n={n3}")
        rep4 = recovery.recover_dispatches(
            now=time.time() + 26 * 3600, stale_hours=24)
        check("stale not double-flagged",
              rep4["stale_flagged"] == [] and len(filed_ids()) == n3)
    finally:
        for r in restores:
            r()


def test_reanchor_repairs_stale_anchor():
    # Authorized bulk migration: reformat the prefix AFTER chaining began.
    # Chain correctly breaks; re-anchor repairs it, content preserved,
    # repair logged.
    tmp = fresh_dir()
    log = tmp / "log.jsonl"
    # Legacy unchained prefix: makes the genesis anchor byte-sensitive.
    # Written in canonical (no-space) form so the reformat changes bytes.
    with open(log, "w") as f:
        f.write('{"legacy":1}\n{"legacy":2}\n')
    for i in range(3):
        integrity.append_chained(log, {"op": f"op-{i}", "v": i})
    # Simulate the operator's bulk rewrite: same content, new bytes
    # (different separators — still one record per line).
    lines = []
    for raw in log.read_bytes().split(b"\n"):
        if not raw.strip():
            continue
        r = json.loads(raw)
        lines.append(json.dumps(r, separators=(", ", ": ")).encode("utf-8"))
    log.write_bytes(b"\n".join(lines) + b"\n")
    ok, bad = integrity.verify_chain(log)
    check("reformatted prefix breaks the anchor", ok is False and bad == 3,
          f"got {(ok, bad)}")
    rep = recovery.reanchor_suffix(
        log, reason="test: authorized reformat",
        authorized_by="recovery-tests")
    check("re-anchor repairs", rep["chain_ok_after"] is True,
          f"reanchored={rep.get('reanchored')}")
    check("content preserved through re-anchor",
          [integrity._strip_meta(json.loads(l)) for l in
           log.read_bytes().split(b"\n") if l.strip()][:5]
          == [{"legacy": 1}, {"legacy": 2}]
          + [{"op": f"op-{i}", "v": i} for i in range(3)])
    # Note: legacy content {"legacy":1} vs {"legacy": 1} is the same JSON.
    # Repair record is chained and auditable.
    recs = [json.loads(l) for l in log.read_bytes().split(b"\n")
            if l.strip()]
    repairs = [r for r in recs if r.get("repair") == "reanchor_suffix"]
    check("repair logged as chained record",
          len(repairs) == 1 and repairs[0].get("_record_hash")
          and repairs[0]["reason"] == "test: authorized reformat")
    ok2, _ = integrity.verify_chain(log)
    check("chain verifies end-to-end after re-anchor", ok2)


def test_reanchor_requires_attribution():
    tmp = fresh_dir()
    log = tmp / "log.jsonl"
    log.write_bytes(b'{"a": 1}\n')
    for bad_args in [("", ""), ("reason", ""), ("", "who")]:
        try:
            recovery.reanchor_suffix(log, reason=bad_args[0],
                                     authorized_by=bad_args[1])
            raised = False
        except ValueError:
            raised = True
        check(f"re-anchor refuses unattributed ({bad_args})", raised)
    # No-op on a healthy chain.
    integrity.append_chained(log, {"op": "x"})
    rep = recovery.reanchor_suffix(
        log, reason="noop", authorized_by="recovery-tests")
    check("re-anchor no-op when valid", rep["reanchored"] is False)


def test_check_all_readonly():
    # check_all touches only live files, and only reads them.
    rep = recovery.check_all()
    check("check_all returns expected keys",
          set(("at", "chains", "seals", "dispatches", "healthy")) <= set(rep))
    check("chains section well-formed",
          all(set(("ok", "records", "chained", "first_bad_line")) <= set(v)
              for v in rep["chains"].values()))
    check("healthy is a bool", isinstance(rep["healthy"], bool),
          f"healthy={rep['healthy']}")


if __name__ == "__main__":
    test_drain_crash_idempotent()
    test_torn_write_recovery()
    test_corrupt_tail_recovery()
    test_midchain_corruption_drops_suffix_loudly()
    test_lock_released_on_sigkill()
    test_reconcile_after_crash()
    test_reanchor_repairs_stale_anchor()
    test_reanchor_requires_attribution()
    test_check_all_readonly()
    print()
    n_pass = sum(1 for r, _, _ in results if r == PASS)
    print(f"{n_pass}/{len(results)} recovery tests pass")
    sys.exit(0 if n_pass == len(results) else 1)
