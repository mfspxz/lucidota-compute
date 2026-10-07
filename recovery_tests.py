"""
Recovery tests — war-001-recovery.

Closes the court's RECOVERY gate for the compute stack. Crash safety is
proven here by REAL SIGKILLs (os.fork + signal.SIGKILL), not by raised
exceptions standing in for a kill. Kill points:

1. SIGKILL mid-drain (child process)  -> no orphan dispatched rows,
                                        re-drain idempotent (no dupes)
1b. SIGKILL during _append_event       -> tmp+fsync+rename keeps the log
       (tight loop, 3 rounds)            a contiguous prefix: every line
                                        parses, no lost middle records
1c. fsync+rename pattern              -> asserted by instrumenting os.fsync
                                        and os.replace, not by code review
2. Torn write during ledger append     -> chain detects, recovery truncates
                                          to longest valid prefix, chain
                                          continues (legacy/corrupt files)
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


def test_drain_sigkill_idempotent():
    # F1 (factory-fix-002): REAL SIGKILL mid-drain, not a raised
    # RuntimeError. Fork a child running Q.drain(); SIGKILL it at a random
    # point; the parent then verifies the crash invariants and re-drains.
    import os
    import random
    import signal
    tmp = fresh_dir()
    restores = [
        patch(Q, "QUEUE_PATH", tmp / "queue.jsonl"),
        patch(D, "DISPATCHES_PATH", tmp / "dispatches.jsonl"),
        patch(court, "FALSIFICATION_LEDGER", tmp / "falsification.jsonl"),
        _fake_governor(),
    ]
    try:
        tids = [Q.add(f"objective {i}", priority="P1")["task_id"]
                for i in range(12)]
        landed = 0
        for round_no in range(6):
            if round_no > 0:
                # Replenish: add fresh queued tasks so the next child has
                # real drain work to die in the middle of.
                tids += [Q.add(f"refill {round_no}-{i}", priority="P1")["task_id"]
                         for i in range(4)]
            pid = os.fork()
            if pid == 0:
                try:
                    # Slow the child only (post-fork patch): 25ms per
                    # dispatch creation, so the parent's SIGKILL reliably
                    # lands mid-drain instead of after it.
                    real_cd = D.create_dispatch

                    def slow_cd(*a, **k):
                        time.sleep(0.025)
                        return real_cd(*a, **k)

                    D.create_dispatch = slow_cd
                    Q.drain(None)
                except Exception:
                    pass
                finally:
                    os._exit(0)
            time.sleep(random.uniform(0.005, 0.08))
            # WNOHANG first: kill() succeeds on an already-exited zombie,
            # which would falsely report "killed".
            exited_pid, _ = os.waitpid(pid, os.WNOHANG)
            if exited_pid == 0:
                os.kill(pid, signal.SIGKILL)
                landed += 1
                _, status = os.waitpid(pid, 0)
                check(f"drain sigkill round {round_no}: died by SIGKILL",
                      os.WIFSIGNALED(status)
                      and os.WTERMSIG(status) == signal.SIGKILL)
            # Invariants hold regardless of when the kill landed.
            rows = {r["task_id"]: r for r in Q._load()}
            state = D._fold_state()
            orphans = [tid for tid, r in rows.items()
                       if r["status"] == "dispatched"
                       and not any(s["task_id"] == tid
                                   for s in state.values())]
            check(f"drain sigkill round {round_no}: no orphan dispatched rows",
                  orphans == [], f"orphans={orphans}")
            if landed >= 2:
                break
        check("SIGKILL landed mid-drain at least twice", landed >= 2,
              f"landed={landed}")

        # Re-drain must complete without duplicates (reuses open dispatches).
        while Q.drain(None, limit=100):
            pass
        rows = {r["task_id"]: r for r in Q._load()}
        ok = all(rows[tid]["status"] == "dispatched"
                 and rows[tid].get("dispatch_id")
                 and D.get_dispatch(rows[tid]["dispatch_id"]) is not None
                 for tid in tids)
        check("drain completes after SIGKILLs", ok)
        events = D._load_events()
        for tid in tids:
            n = sum(1 for e in events
                    if e["event"] == "dispatched" and e["task_id"] == tid)
            check(f"exactly one dispatch for {tid[:14]}", n == 1, f"n={n}")
        check("drain at rest is no-op", Q.drain(None) == [])
    finally:
        for r in restores:
            r()


def test_append_event_sigkill_atomic():
    # F1 (factory-fix-002): REAL SIGKILL during _append_event. The child
    # hammers the event log in a tight loop; the parent SIGKILLs it at
    # random points. Crash-atomic append (tmp + fsync + rename) guarantees:
    # every line parses (no corrupt folds), and the written seqs are a
    # contiguous prefix 0..k — no torn lines, no lost middle records.
    import os
    import random
    import signal
    tmp = fresh_dir()
    restore = patch(D, "DISPATCHES_PATH", tmp / "dispatches.jsonl")
    try:
        for round_no in range(3):
            log = tmp / f"events-{round_no}.jsonl"
            D.DISPATCHES_PATH = log
            pid = os.fork()
            if pid == 0:
                try:
                    for i in range(100000):
                        D._append_event("dispatched", f"kill-{i}", seq=i)
                finally:
                    os._exit(0)
            time.sleep(random.uniform(0.05, 0.4))
            exited_pid, _ = os.waitpid(pid, os.WNOHANG)
            if exited_pid == 0:
                os.kill(pid, signal.SIGKILL)
                killed = True
                _, status = os.waitpid(pid, 0)
                check(f"eventlog sigkill round {round_no}: died by SIGKILL",
                      os.WIFSIGNALED(status)
                      and os.WTERMSIG(status) == signal.SIGKILL)
            else:
                killed = False
            raw = [ln for ln in log.read_bytes().split(b"\n") if ln.strip()]
            recs, ok = [], True
            for ln in raw:
                try:
                    recs.append(json.loads(ln))
                except Exception:
                    ok = False
                    break
            check(f"eventlog sigkill round {round_no}: no corrupt folds",
                  ok and len(raw) > 0, f"lines={len(raw)}")
            seqs = [r.get("seq") for r in recs]
            check(f"eventlog sigkill round {round_no}: contiguous prefix, "
                  f"no lost dispatches",
                  seqs == list(range(len(seqs))), f"k={len(seqs)}")
            st = D._fold_state()
            check(f"eventlog sigkill round {round_no}: fold consistent",
                  len(st) == len(seqs)
                  and all(f"kill-{i}" in st for i in range(len(seqs))))
    finally:
        restore()


def test_append_event_calls_fsync_and_rename():
    # F1 (factory-fix-002): prove the atomic pattern is actually used —
    # fsync on the tmp file AND the atomic rename, not just claimed.
    import os
    tmp = fresh_dir()
    restore = patch(D, "DISPATCHES_PATH", tmp / "dispatches.jsonl")
    calls = {"fsync": 0, "replace": 0}
    real_fsync, real_replace = os.fsync, os.replace
    os.fsync = lambda fd: (calls.__setitem__(
        "fsync", calls["fsync"] + 1), real_fsync(fd))[1]
    os.replace = lambda a, b: (calls.__setitem__(
        "replace", calls["replace"] + 1), real_replace(a, b))[1]
    try:
        D._append_event("dispatched", "d-probe")
        check("append_event fsyncs (file + dir)", calls["fsync"] >= 2,
              f"fsync={calls['fsync']}")
        check("append_event uses atomic rename", calls["replace"] == 1,
              f"replace={calls['replace']}")
        # And the source itself shows the pattern (belt and suspenders).
        src = Path(D.__file__).read_text()
        check("atomic pattern in dispatch source",
              "atomic_append_jsonl" in src)
    finally:
        os.fsync, os.replace = real_fsync, real_replace
        restore()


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
    test_drain_sigkill_idempotent()
    test_append_event_sigkill_atomic()
    test_append_event_calls_fsync_and_rename()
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
