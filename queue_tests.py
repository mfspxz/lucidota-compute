"""WAVE5-3 queue tests: add/mark locking, atomic save, claim lease
(claimed_at/lease_expires_at), reaper TTL, concurrent producers.

Isolated tmp QUEUE_PATH; live queue.jsonl never touched.
Run: python3 queue_tests.py
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

CDIR = Path(__file__).resolve().parent
sys.path.insert(0, str(CDIR))
import queue as Q

_tmp = Path(tempfile.mkdtemp(prefix="queue-tests-"))
Q.QUEUE_PATH = _tmp / "queue.jsonl"

results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok)))
    print(f"{'PASS' if ok else 'FAIL'} {name} {detail if not ok else ''}")


def rows():
    return {r["task_id"]: r for r in Q._load()}


# --- lease stamps + reaper TTL -------------------------------------------
a = Q.add("lease-a")["task_id"]
v = Q.claim(a, "w1", ttl_seconds=60, now=1000.0)
r = rows()[a]
check("claim stamps claimed_at/lease_expires_at",
      v == 1 and r["claimed_at"] == 1000.0
      and r["lease_expires_at"] == 1060.0, str(r))
check("reap before expiry is no-op", Q.reap_expired(now=1059.0) == []
      and rows()[a]["status"] == "claimed")
check("renew extends lease (fenced owner)",
      Q.renew_claim(a, "w1", v, ttl_seconds=60, now=1050.0)
      and rows()[a]["lease_expires_at"] == 1110.0)
check("renew refused for wrong claimant/version",
      not Q.renew_claim(a, "w2", v, now=1050.0)
      and not Q.renew_claim(a, "w1", v + 9, now=1050.0))
check("reap after expiry requeues + bumps version + counts",
      Q.reap_expired(now=1111.0) == [a]
      and rows()[a]["status"] == "queued"
      and rows()[a]["version"] == v + 1
      and rows()[a]["reap_count"] == 1
      and "claimed_at" not in rows()[a])
# stale owner fenced after reap + re-claim by same claimant string
v2 = Q.claim(a, "w1", ttl_seconds=60, now=2000.0)
check("stale version update refused after reap/re-claim",
      v2 == v + 2
      and not Q._locked_update(a, "claimed", "w1",
                               expected_version=v, status="blocked")
      and rows()[a]["status"] == "claimed")

# legacy claimed row (no claimed_at): age UNKNOWN, never reaped;
# dispatched row with expired lease: never reaped here.
legacy = Q.add("legacy")["task_id"]
disp = Q.add("disp")["task_id"]
recs = Q._load()
for rec in recs:
    if rec["task_id"] == legacy:
        rec.update(status="claimed", claimed_by="ghost", version=3)
    if rec["task_id"] == disp:
        rec.update(status="dispatched", claimed_at=1.0,
                   lease_expires_at=2.0)
with Q._lock():
    Q._save(recs)
check("legacy no-claimed_at + dispatched rows never reaped",
      Q.reap_expired(now=10**9) == [a]  # only the expired claim
      and rows()[legacy]["status"] == "claimed"
      and rows()[disp]["status"] == "dispatched")
Q.claim(a, "w1", ttl_seconds=60, now=3000.0)
check("reap exclude_task_ids protects open-dispatch rows",
      Q.reap_expired(now=10**9, exclude_task_ids={a}) == []
      and rows()[a]["status"] == "claimed")

# --- atomic save: crash at replace leaves old file intact ----------------
before = Q.QUEUE_PATH.read_bytes()
real_replace = os.replace
os.replace = lambda *x: (_ for _ in ()).throw(OSError("crash"))
try:
    try:
        Q.mark(a, "blocked")
        crashed = False
    except OSError:
        crashed = True
finally:
    os.replace = real_replace
check("save crash at replace: old file intact, tmp cleaned",
      crashed and Q.QUEUE_PATH.read_bytes() == before
      and not list(_tmp.glob("*.tmp-*")))
fsyncs = []
real_fsync = os.fsync
os.fsync = lambda fd: fsyncs.append(fd)
try:
    check("mark returns True for existing row", Q.mark(a, "blocked"))
finally:
    os.fsync = real_fsync
check("atomic save fsyncs file + directory", len(fsyncs) >= 2,
      f"fsyncs={len(fsyncs)}")
check("mark missing row returns False, no rewrite needed",
      Q.mark("task-nope", "blocked") is False)
check("mark_many batch", Q.mark_many([(a, "queued", ""),
                                      ("task-nope", "queued", "")]) == 1
      and rows()[a]["status"] == "queued")

# --- concurrent producers vs mark/claim rewrites (lost-update hunt) ------
seed_ids = [Q.add(f"seed-{i}")["task_id"] for i in range(20)]
base = len(rows())
errors: list[str] = []
barrier = threading.Barrier(12)


def producer(n):
    try:
        barrier.wait(timeout=30)
        for i in range(50):
            Q.add(f"prod-{n}-{i}")
    except Exception as e:
        errors.append(f"producer{n}: {e!r}")


def marker(n):
    try:
        barrier.wait(timeout=30)
        for i in range(100):
            Q.mark(seed_ids[(n + i) % len(seed_ids)],
                   "blocked" if i % 2 else "queued")
    except Exception as e:
        errors.append(f"marker{n}: {e!r}")


threads = ([threading.Thread(target=producer, args=(n,))
            for n in range(8)]
           + [threading.Thread(target=marker, args=(n,))
              for n in range(4)])
for t in threads:
    t.start()
for t in threads:
    t.join(timeout=120)
all_rows = Q._load()
check("concurrent producers+markers: no errors, no lost rows",
      not errors and len(all_rows) == base + 400
      and len({r['task_id'] for r in all_rows}) == base + 400,
      f"errors={errors} rows={len(all_rows)} base={base}")
# every line parses (no torn/interleaved writes)
lines = Q.QUEUE_PATH.read_text().splitlines()
check("queue file: every line valid JSON",
      len(lines) == base + 400
      and all(json.loads(x) for x in lines))

# --- multi-process producers ----------------------------------------------
child = (
    "import importlib.util,sys;"
    "spec=importlib.util.spec_from_file_location('cq',sys.argv[1]);"
    "m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);"
    "from pathlib import Path;m.QUEUE_PATH=Path(sys.argv[2]);"
    "[m.add(f'child-{sys.argv[3]}-{i}') for i in range(40)]")
procs = [subprocess.Popen(
    [sys.executable, "-c", child, str(CDIR / "queue.py"),
     str(Q.QUEUE_PATH), str(n)],
    stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    for n in range(4)]
# parent marks concurrently while children produce
for i in range(60):
    Q.mark(seed_ids[i % len(seed_ids)], "queued")
outs = [p.communicate(timeout=120) for p in procs]
check("multi-process producers + parent marks: no lost rows",
      all(p.returncode == 0 for p in procs)
      and len(Q._load()) == base + 400 + 160,
      f"rc={[p.returncode for p in procs]} err={[o[1][-200:] for o in outs]}"
      f" rows={len(Q._load())}")

# --- claim race exactly-one under new lock --------------------------------
race = Q.add("race")["task_id"]
wins: list[int] = []
b2 = threading.Barrier(16)


def racer(n):
    b2.wait(timeout=30)
    got = Q.claim(race, f"racer-{n}", ttl_seconds=60)
    if got is not None:
        wins.append(got)


ts = [threading.Thread(target=racer, args=(n,)) for n in range(16)]
for t in ts:
    t.start()
for t in ts:
    t.join(timeout=60)
check("16-thread claim race: exactly one winner with lease",
      len(wins) == 1 and rows()[race]["claimed_at"] > 0)

n_pass = sum(1 for _, ok in results if ok)
print(f"\n{n_pass}/{len(results)} queue tests pass")
sys.exit(0 if n_pass == len(results) else 1)
