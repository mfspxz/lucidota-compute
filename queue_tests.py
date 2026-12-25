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

# WAVE7: re-claim with a LIVE lease (real clock) — the fixture
# leases above are epoch-1970 and now correctly fence owner marks.
Q.reap_expired(now=10**9)
Q.claim(a, "w1", ttl_seconds=3600)

# --- atomic save: crash at replace leaves old file intact ----------------
before = Q.QUEUE_PATH.read_bytes()
real_replace = os.replace
os.replace = lambda *x: (_ for _ in ()).throw(OSError("crash"))
try:
    try:
        Q.mark(a, "blocked", claimant="w1",
               expected_version=rows()[a]["version"])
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
    check("fenced mark returns True for claimed row",
          Q.mark(a, "blocked", claimant="w1",
                 expected_version=rows()[a]["version"]))
finally:
    os.fsync = real_fsync
check("atomic save fsyncs file + directory", len(fsyncs) >= 2,
      f"fsyncs={len(fsyncs)}")
check("mark missing row returns False, no rewrite needed",
      Q.mark("task-nope", "blocked", claimant="w1") is False)
check("mark_many batch (fenced dict + missing row)",
      Q.mark_many([{"task_id": a, "status": "queued",
                    "claimant": "w1",
                    "expected_version": rows()[a]["version"]},
                   {"task_id": "task-nope", "status": "queued",
                    "claimant": "w1"}]) == 1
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
                   "blocked" if i % 2 else "queued",
                   claimant=f"marker-{n}")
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
    Q.mark(seed_ids[i % len(seed_ids)], "queued", claimant="parent")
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

# --- WAVE6 mark fencing ---------------------------------------------------
mf = Q.add("mark-fence")["task_id"]
check("named-claimant mark on never-claimed queued row applies",
      Q.mark(mf, "blocked", claimant="burn-test")
      and rows()[mf]["status"] == "blocked"
      and rows()[mf]["marked_by"] == "burn-test")
Q.mark(mf, "queued", claimant="burn-test")
vmf = Q.claim(mf, "owner", ttl_seconds=60)
check("anonymous mark refused on claimed row (claimant required)",
      not Q.mark(mf, "completed", claimant="")
      and rows()[mf]["status"] == "claimed")
check("claimant without expected_version refused on claimed row",
      not Q.mark(mf, "completed", claimant="owner")
      and rows()[mf]["status"] == "claimed")
check("fenced mark wrong claimant/version refused",
      not Q.mark(mf, "completed", claimant="other",
                 expected_version=vmf)
      and not Q.mark(mf, "completed", claimant="owner",
                     expected_version=vmf + 1))
# reap + requeue: version bumped, stale unfenced burn mark still refused
recs = Q._load()
for rec in recs:
    if rec["task_id"] == mf:
        rec["lease_expires_at"] = 1.0
with Q._lock():
    Q._save(recs)
Q.reap_expired(now=10**9)
check("stale named mark refused after reap to queued",
      rows()[mf]["status"] == "queued"
      and not Q.mark(mf, "completed", claimant="burn-test")
      and rows()[mf]["status"] == "queued")
term = Q.add("terminal")["task_id"]
Q.mark(term, "completed", claimant="burn-test")
check("terminal row refuses every mark (no resurrection)",
      not Q.mark(term, "queued", claimant="burn-test")
      and not Q.mark(term, "failed", claimant="burn-test",
                     expected_version=0)
      and rows()[term]["status"] == "completed")

# --- WAVE6 atomic dispatch check-and-create -------------------------------
import dispatch as D
D.DISPATCHES_PATH = _tmp / "dispatches.jsonl"


class _Dec:
    chosen_source = "local"
    decision_hash = "dh"
    strategy = "s"
    reason = "r"


created_flags: list[bool] = []
created_ids: list[str] = []
b3 = threading.Barrier(16)


def creator():
    b3.wait(timeout=30)
    did, created = D.create_dispatch_if_no_open(_Dec(), task_id="atomic-1")
    created_ids.append(did)
    created_flags.append(created)


ts = [threading.Thread(target=creator) for _ in range(16)]
for t in ts:
    t.start()
for t in ts:
    t.join(timeout=60)
check("16-thread create_if_no_open: exactly one created, one id",
      sum(created_flags) == 1 and len(set(created_ids)) == 1,
      f"created={sum(created_flags)} ids={set(created_ids)}")

# --- WAVE6 drain heartbeat renew + lease-lost fence -----------------------
import time as _time
import types as _types


def _fake_modules(govern_fn):
    gov = _types.ModuleType("governor")
    gov.govern = govern_fn
    rec = _types.ModuleType("recovery")
    rec.open_dispatch_for = lambda tid: D.open_dispatch_for(tid)
    old = {k: sys.modules.get(k) for k in ("governor", "recovery")}
    sys.modules["governor"] = gov
    sys.modules["recovery"] = rec
    sys.modules["dispatch"] = D
    return old


def _restore(old):
    for k, v in old.items():
        if v is None:
            sys.modules.pop(k, None)
        else:
            sys.modules[k] = v


def _isolate(keep):
    recs = Q._load()
    for rec in recs:
        if rec["task_id"] != keep and rec["status"] == "queued":
            rec["status"] = "blocked"
    with Q._lock():
        Q._save(recs)


slow = Q.add("slow-govern")["task_id"]
_isolate(slow)
reaped_during: list = []


def slow_govern(task, proposer="queue"):
    _time.sleep(0.45)  # > claim TTL 0.3; heartbeat must renew
    reaped_during.extend(Q.reap_expired())
    return {"decision": _Dec(), "receipt": {"decision_hash": "dh-slow"}}


old = _fake_modules(slow_govern)
try:
    out = Q.drain(None, limit=1, claim_ttl_seconds=0.3,
                  heartbeat_interval_seconds=0.05)
finally:
    _restore(old)
check("heartbeat renews during slow govern: not reaped, dispatched",
      slow not in reaped_during and out and out[0]["dispatch_id"]
      and rows()[slow]["status"] == "dispatched",
      f"reaped={reaped_during} out={out}")

lost = Q.add("lease-lost")["task_id"]
_isolate(lost)


def stealing_govern(task, proposer="queue"):
    # Simulate lease expiry + reap + rival claim mid-govern.
    recs = Q._load()
    for rec in recs:
        if rec["task_id"] == lost:
            rec["lease_expires_at"] = 1.0
    with Q._lock():
        Q._save(recs)
    Q.reap_expired(now=10**9)
    Q.claim(lost, "rival", ttl_seconds=60)
    return {"decision": _Dec(), "receipt": {"decision_hash": "dh-lost"}}


old = _fake_modules(stealing_govern)
try:
    # Long heartbeat interval: final renew fence is under test,
    # not a heartbeat racing the simulated reap.
    out = Q.drain(None, limit=1, claim_ttl_seconds=60,
                  heartbeat_interval_seconds=10)
finally:
    _restore(old)
check("lease lost during govern: no dispatch created, fenced report",
      out and out[0]["dispatch_id"] == ""
      and "fenced" in out[0]["reason"]
      and D.open_dispatch_for(lost) is None
      and rows()[lost]["claimed_by"] == "rival",
      f"out={out}")


# --- WAVE7 claimant required / heartbeat expiry ---------------------------
anon = Q.add("anon-mark")["task_id"]
check("anonymous mark refused on never-claimed row",
      not Q.mark(anon, "blocked", claimant="")
      and rows()[anon]["status"] == "queued")
try:
    Q.mark_many([(anon, "blocked", "")])
    tuple_refused = False
except ValueError:
    tuple_refused = True
check("mark_many tuple form refused (no claimant carrier)",
      tuple_refused and rows()[anon]["status"] == "queued")
check("mark_many dict without claimant refused, not applied",
      Q.mark_many([{"task_id": anon, "status": "blocked"}]) == 0
      and rows()[anon]["status"] == "queued")

exp = Q.add("expiry-fence")["task_id"]
vexp = Q.claim(exp, "owner", ttl_seconds=10, now=1000.0)
check("renew after expiry refused even unreaped (no resurrection)",
      not Q.renew_claim(exp, "owner", vexp, ttl_seconds=60, now=1011.0)
      and rows()[exp]["lease_expires_at"] == 1010.0)
check("renew before expiry still extends (negative control)",
      Q.renew_claim(exp, "owner", vexp, ttl_seconds=60, now=1009.0))
# force lapse again, then owner mark/update must refuse pre-reap
recs = Q._load()
for rec in recs:
    if rec["task_id"] == exp:
        rec["lease_expires_at"] = 1.0
with Q._lock():
    Q._save(recs)
check("fenced mark refused on expired lease pre-reap",
      not Q.mark(exp, "completed", claimant="owner",
                 expected_version=vexp)
      and rows()[exp]["status"] == "claimed")
check("locked owner update refused on expired lease pre-reap",
      not Q._locked_update(exp, "claimed", "owner",
                           expected_version=vexp, status="blocked")
      and rows()[exp]["status"] == "claimed")
hb_row = Q.add("heartbeat-clamp")["task_id"]
vhb = Q.claim(hb_row, "owner", ttl_seconds=0.3)
with Q._claim_heartbeat(hb_row, "owner", vhb, 0.3,
                        interval_seconds=10) as hb_state:
    _time.sleep(0.45)  # > TTL: only a clamped interval keeps it live
check("heartbeat interval clamped below TTL: lease kept live",
      not hb_state["lost"] and hb_state["renews"] >= 1
      and rows()[hb_row]["status"] == "claimed",
      f"hb={hb_state}")


# --- WAVE8 H2 expired lease fences dispatched/executing marks ---
for _st in ("dispatched", "executing"):
    _t = Q.add(f"wave8-exp-{_st}")["task_id"]
    _v = Q.claim(_t, "owner", ttl_seconds=3600)
    recs = Q._load()
    for rec in recs:
        if rec["task_id"] == _t:
            rec["status"] = _st; rec["lease_expires_at"] = 1.0
    with Q._lock(): Q._save(recs)
    check(f"wave8 expired-lease {_st} terminal mark refused",
          not Q.mark(_t, "completed", claimant="owner", expected_version=_v)
          and rows()[_t]["status"] == _st)
    # live-lease control: same mark applies
    recs = Q._load()
    for rec in recs:
        if rec["task_id"] == _t: rec["lease_expires_at"] = _time.time() + 3600
    with Q._lock(): Q._save(recs)
    check(f"wave8 live-lease {_st} terminal mark applies (control)",
          Q.mark(_t, "completed", claimant="owner", expected_version=_v))


n_pass = sum(1 for _, ok in results if ok)
print(f"\n{n_pass}/{len(results)} queue tests pass")
sys.exit(0 if n_pass == len(results) else 1)
