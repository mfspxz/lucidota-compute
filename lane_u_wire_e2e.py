#!/usr/bin/env python3
"""nim296 rows 80/81/164/214 + 227 wire + adversarial +
production-E2E (night lane U).

compute_host composition root over the real owners:
absurd-leadtime dispatch via lane_u_consumer (80), evidence-desk
engine review via node (81), full-send wo031 Landlock fixture
harness (164), full-send brief-lint + fixture suite (214), and
the row-227 startup recovery admission gate (torn state log
blocks admission receipted, recovery.reconcile truncates the
torn suffix loudly and reopens; corrupt budget blocks and is
not auto-repaired). argv `call` + stdin JSONL `serve`, identical
sequence on fresh state per transport, equal stable receipt per
step, comparator mutations, receipted denials, SIGKILL restart
with gate transition on the restarted serve.

No NIM, no provider call; proof-ledger never read/written;
organelles dirty e2e-consumer fixture untouched (organelle-host
compiled read-only into the build cache). Owner sources are
hash-pinned below (non-git custody via this committed harness).
Build cache: $LANE_U_BUILD_DIR or compute/.lane-u-build (real
disk — Rust target/ fills the 512MB /tmp tmpfs).
Run: python3 lane_u_wire_e2e.py
"""
import hashlib
import json
import os
import signal
import subprocess
import sys
import tempfile
from pathlib import Path

CDIR = Path(__file__).resolve().parent
W = Path.home() / "workspace"
TMP = Path(tempfile.mkdtemp(prefix="lane-u-wire-"))
BUILD = Path(os.environ.get("LANE_U_BUILD_DIR", CDIR / ".lane-u-build"))
ENV = {**os.environ, "LANE_U_BUILD_DIR": str(BUILD)}
CHECKS = []

PINS = {
    "absurd-leadtime/src/lib.rs":
        "7055b2a83c7f664575090475c2a076814372a87c678d21a47a6863860e932545",
    "evidence-desk-v03/evidence-desk-engine/src/engine.ts":
        "15b3bd223eb1c9b526cff94d955d775be342cb58e3fe2a4acdbf76bec8b3c167",
    "evidence-desk-v03/evidence-desk-engine/src/cli.ts":
        "fa51c4528509c2d4db0da4baaf583104875ea9002758d22115de4a664d1cb1d8",
    "full-send/wo-200/wo031-fixture/src/main.rs":
        "4932c702bd26c41f133e906d36c651ad3078734ae8a41834cd090d35fc73fb7a",
    "full-send/brief-lint.sh":
        "e71cfac4ad2f3385c31983e453a47ff1d6d4dd4450393253f73b57b2dfb3eb02",
    "full-send/brief-lint-test.sh":
        "29cfca8d7d67f62a0dd35dc206fa386663c5bbce06ba07c8933124750776f924",
    "compute/recovery.py":
        "299dcf2758d35cbec1aa4559d3979f6827312b950a58fccaed722a028fd54bb9",
}


def item(uuid, wt, enq, done):
    return {"job_uuid": uuid, "queue_name": "q", "work_type": wt,
            "enqueued_ts": enq, "done_ts": done}


LEAD_STEPS = [
    {"op": "ingest_batch", "input": {"items": [
        item("f1", "fast", 100, 110), item("f2", "fast", 100, 111),
        item("f3", "fast", 100, 112), item("f4", "fast", 100, 113),
        item("f5", "fast", 100, 300),
        item("s1", "slow", 100, 1000), item("s2", "slow", 100, 1050),
        item("c1", "slow", 100, None)]}},
    {"op": "lead_times", "input": {}},
    {"op": "outliers", "input": {}},
    {"op": "parasite_rank",
     "input": {"now_ts": 2000, "half_life_s": 1000}},
    {"op": "inflight", "input": {"now_ts": 2000}},
    {"op": "window_suspects", "input": {"t0": 105, "t1": 115}},
    {"op": "ingest_batch", "input": {"items": [
        item("f1", "fast", 0, 1)]}},                    # duplicate
    {"op": "ingest_batch", "input": {"items": [
        item("x1", "fast", 50, 40)]}},                  # done<enqueued
    {"op": "ingest_batch", "input": {"items": [
        item("", "fast", 0, 1)]}},                      # empty uuid
    {"op": "nope", "input": {}},                        # unknown op
]
LEAD_MUTATED = [
    {"op": "ingest_batch", "input": {"items": [
        item("f1", "fast", 100, 1100), item("s1", "slow", 100, 105)]}},
    {"op": "parasite_rank",
     "input": {"now_ts": 2000, "half_life_s": 1000}},
]
SOURCE = [{"name": "s.txt",
           "text": "The accuracy was 92 percent on the held out set. "
                   "Precision was 90 percent."}]
SEQUENCE = [
    ("leadtime.dispatch", {"steps": LEAD_STEPS}, True),
    ("leadtime.dispatch", {"steps": LEAD_MUTATED}, True),   # mutation
    ("leadtime.dispatch", {"steps": []}, False),            # denial
    ("evidence.review",
     {"draft": "The accuracy was 92 percent on the held out set.",
      "sources": SOURCE}, True),
    ("evidence.review",
     {"draft": "The accuracy was 93 percent on the held out set.",
      "sources": SOURCE}, True),                            # mutation
    ("evidence.review",
     {"draft": "The moon is made of green cheese and orbits "
               "twice daily.", "sources": SOURCE}, True),
    ("evidence.review", {"draft": "Anything at all here today.",
                         "sources": []}, False),            # denial
    ("fullsend.brief_lint", {"variant": "suite"}, True),
    ("fullsend.brief_lint", {"variant": "pass"}, True),
    ("fullsend.brief_lint", {"variant": "mutated"}, True),
    ("fullsend.brief_lint", {"variant": "missing"}, True),
    ("fullsend.brief_lint", {"variant": "nope"}, False),    # denial
    ("fullsend.wo031", {"variant": "run"}, True),
    ("fullsend.wo031", {"variant": "nope"}, False),         # denial
    ("recovery.check", {}, True),
    ("recovery.reconcile", {}, True),
    ("nope.op", {}, False),                                 # unknown
]


def check(name, cond, detail=""):
    CHECKS.append(name)
    print(("PASS" if cond else "FAIL"), name, detail)
    if not cond:
        raise AssertionError(f"{name}: {detail}")


def run_argv(state):
    results = []
    for op, inp, _ in SEQUENCE:
        p = subprocess.run(
            [sys.executable, str(CDIR / "compute_host.py"),
             "--state", str(state), "call", "--op", op,
             "--input", json.dumps(inp)],
            capture_output=True, text=True, timeout=900, env=ENV, cwd=CDIR)
        results.append(json.loads(p.stdout.strip().splitlines()[-1]))
    return results


def serve(state):
    return subprocess.Popen(
        [sys.executable, str(CDIR / "compute_host.py"),
         "--state", str(state), "serve"],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE,
        stderr=subprocess.PIPE, text=True, env=ENV, cwd=CDIR)


def ask(proc, op, inp):
    proc.stdin.write(json.dumps({"op": op, "input": inp}) + "\n")
    proc.stdin.flush()
    return json.loads(proc.stdout.readline())


def main():
    for rel, want in PINS.items():
        got = hashlib.sha256((W / rel).read_bytes()).hexdigest()
        check(f"pin {rel}", got == want, got[:12])

    argv_state = TMP / "argv-state"
    stdin_state = TMP / "stdin-state"
    argv = run_argv(argv_state)
    proc = serve(stdin_state)
    try:
        stdin = [ask(proc, op, inp) for op, inp, _ in SEQUENCE]
        for i, ((op, inp, want_ok), a, s) in enumerate(
                zip(SEQUENCE, argv, stdin)):
            check(f"step{i} {op} ok={want_ok}",
                  a["ok"] is want_ok and s["ok"] is want_ok,
                  f"argv={a.get('error', a.get('output'))} "
                  f"stdin={s.get('error', s.get('output'))}"[:300])
            check(f"step{i} {op} equal receipt",
                  a["receipt_hash"] == s["receipt_hash"],
                  a["receipt_hash"][:12])

        lead = argv[0]["output"]["results"]
        check("80 codon+ingest",
              argv[0]["output"]["codon"] == "lt"
              and lead[0]["output"]["ingested"] == 8)
        check("80 outlier f5",
              [h["job_uuid"] for h in lead[2]["output"]["fast"]] == ["f5"])
        check("80 prime suspect slow, mutation flips to fast",
              lead[3]["output"]["prime_suspect"] == "slow"
              and argv[1]["output"]["results"][1]["output"]
                  ["prime_suspect"] == "fast"
              and argv[0]["receipt_hash"] != argv[1]["receipt_hash"])
        check("80 inflight c1 + window suspects",
              [h["job_uuid"] for h in lead[4]["output"]] == ["c1"]
              and lead[5]["ok"])
        check("80 per-step denials duplicate/bad-ts/empty/unknown",
              [r["ok"] for r in lead[6:]] == [False] * 4
              and "duplicate" in lead[6]["error"]
              and "unknown op" in lead[9]["error"])
        check("81 supported/conflict/insufficient",
              [argv[i]["output"]["results"][0]["verdict"]
               for i in (3, 4, 5)]
              == ["supported", "conflict", "insufficient"]
              and argv[4]["output"]["results"][0]["reasons"]
              == [{"kind": "number", "values": ["93%"]}])
        check("214 suite+pass clean, mutated+missing refused",
              argv[7]["output"]["rc"] == 0
              and "9 passed, 0 failed" in argv[7]["output"]["lines"][-1]
              and argv[8]["output"]["rc"] == 0
              and argv[9]["output"]["rc"] == 1
              and "forbidden op" in argv[9]["output"]["lines"][0]
              and argv[10]["output"]["rc"] != 0)
        check("164 wo031 PASS refusals staging manifest",
              argv[12]["output"]["verdict_pass"]
              and argv[12]["output"]["policy_refusals"] == 4
              and argv[12]["output"]["staging_succeeded"] == 2
              and argv[12]["output"]["manifest_identical"])
        check("227 gate admitted + reconcile no-op on clean state",
              argv[14]["output"]["admitted"]
              and argv[15]["output"]["repaired"] == []
              and argv[15]["output"]["admitted"])

        # SIGKILL restart + row-227 gate transition: torn tail on
        # the state executions log blocks admission receipted,
        # reconcile truncates it loudly, admission reopens.
        proc.send_signal(signal.SIGKILL)
        proc.wait(timeout=30)
        check("restart wo031 trace durable",
              (stdin_state / "wo031-run/trace.txt").exists())
        (stdin_state / "executions.jsonl").write_text(
            '{"seq": 1, "note": "valid prefix"}\n{"seq": 2, "tor',
            encoding="utf-8")
        proc = serve(stdin_state)
        r = ask(proc, "evidence.review",
                {"draft": "The accuracy was 92 percent on the held "
                          "out set.", "sources": SOURCE})
        check("227 torn log blocks admission receipted",
              r["ok"] is False
              and "recovery admission gate" in r["error"]
              and "executions.jsonl" in r["error"], r.get("error", ""))
        r = ask(proc, "recovery.check", {})
        check("227 check names blocked log",
              r["output"]["admitted"] is False
              and r["output"]["blocked"] == ["executions.jsonl"]
              and r["output"]["logs"]["executions.jsonl"]
                  ["first_bad_line"] == 2)
        r = ask(proc, "recovery.reconcile", {})
        check("227 reconcile truncates torn suffix, reopens",
              r["output"]["admitted"]
              and len(r["output"]["repaired"]) == 1
              and r["output"]["repaired"][0]["truncated_lines"] == 1
              and r["output"]["repaired"][0]["chain_ok_after"])
        r = ask(proc, "evidence.review",
                {"draft": "The accuracy was 92 percent on the held "
                          "out set.", "sources": SOURCE})
        check("227 admission reopened after reconcile",
              r["ok"] is True
              and r["output"]["results"][0]["verdict"] == "supported")
        # Corrupt budget: blocks, reconcile does NOT auto-repair.
        (stdin_state / "budget.json").write_text("{corrupt",
                                                encoding="utf-8")
        r = ask(proc, "evidence.review",
                {"draft": "The accuracy was 92 percent on the held "
                          "out set.", "sources": SOURCE})
        check("227 corrupt budget blocks admission",
              r["ok"] is False and "budget.json" in r["error"])
        r = ask(proc, "recovery.reconcile", {})
        check("227 budget unrepaired by reconcile (honest)",
              r["output"]["admitted"] is False
              and r["output"]["blocked"] == ["budget.json"]
              and r["output"]["budget_ok"] is False)
        (stdin_state / "budget.json").unlink()  # operator repair
        r = ask(proc, "recovery.check", {})
        check("227 admitted after operator budget repair",
              r["output"]["admitted"] is True)
    finally:
        if proc.poll() is None:
            proc.kill()
            proc.wait(timeout=30)
    print(f"LANE-U WIRE {len(CHECKS)}/{len(CHECKS)} PASS")


if __name__ == "__main__":
    main()
