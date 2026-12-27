#!/usr/bin/env python3
"""nim296 rows 184-188/195-197/202-204/232 wire + adversarial +
production-E2E (night lane T).

compute_host composition root over the real owners: babel gate
binary (184), graphapp runtime/kernels/merge + lowland boundary
+ exchange-core classify/ballot via lane_t_consumer (185-188,
202), chimney-etl parse->extract pipeline + etl-exchange +
etl-retrieve via lane_t_chimney_consumer (195-197), organeyes
dispatch.py (203), organeyes-oneshot binary (204), warroom.pack
(232). argv `call` + stdin JSONL `serve`, identical sequence on
fresh state per transport, equal stable receipt per step,
comparator mutations, receipted denials (restricted babel
manifest, unknown graph, empty query, vector dim mismatch,
non-dict warroom bundle, unknown op), SIGKILL restart with
durable babel receipts / chimney bucket / organeyes DB.

No NIM, no provider call: exchange probe/execute lanes and
chimney embed stages are unexercised (residuals kept);
proof-ledger repo is never read/written by the ops (its dirty
fixture untouched; exchange-core's transitive `pl` path dep
compiles read-only into the build cache). Owner sources are
hash-pinned below. Builds cache under $LANE_T_BUILD_DIR or a
temp dir shared by both transports.
Run: python3 lane_t_wire_e2e.py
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
TMP = Path(tempfile.mkdtemp(prefix="lane-t-wire-"))
BUILD = Path(os.environ.get("LANE_T_BUILD_DIR", TMP / "build"))
ENV = {**os.environ, "LANE_T_BUILD_DIR": str(BUILD)}
CHECKS = []

PINS = {
    "babel/src/runner.rs":
        "b9387e066d389b21d33b3e8abdc9c82812bdc8751d715c44a80a99de13423d01",
    "organelles/crates/graphapp/src/merge.rs":
        "4a941aea1261f8911e32ee18dfa5e2309835450ea2674dfa024274fd76722d30",
    "organelles/crates/graphapp/src/engine.rs":
        "0f0c5318667252d8ca8774330a700b27042dbb0537a5d87b014feb4f4970f6c6",
    "lowland/src/claim.rs":
        "2855c41f096d020dd6486bac64004295dc20bcafbe6d1591c2333a2397e40ebf",
    "full-send/projects/krampus-chimney/chimney-etl/etl-retrieve/src/search.rs":
        "95d420d4c87691110b415364e180cd3ea1e032bf28c49ec829090ac641e0c5d4",
    "full-send/projects/krampus-chimney/chimney-etl/etl-parse/src/flow.rs":
        "1bb769f2c4401e418724495cbb80436dbf1cfbab00d2ec1671e8446a47145d15",
    "polymath-factory/work-r1/organeyes/dispatch.py":
        "8da197a8ad694320d424a0cd9ad37068b29127dbbe2780e23429a76236e96a68",
    "polymath-factory/work-r1/organeyes-oneshot/src/main.rs":
        "2c1cd816861d2d719d6e60e51b577615e64cb505a3d4d4833e02cd956fb3a92b",
    "compute/warroom.py":
        "6e5f1165321d682d9238a3b95ca6464438515df94bc23521b01a185fe0438752",
    "polymath-factory/work-r1/exchange-rs-probe/exchange-core/src/adapters.rs":
        "bbf1f2346e8c8840fc6d49a5f73cfbab31bc37a252e0d8169e5e3744ea1070c9",
}

MANIFEST = ("graph path5\ngraph cycle6\nsubjects all\n"
            "transforms all\nseeds 1..2\n")
SEQUENCE = [
    ("babel.gate", {"batch": "lane-t", "manifest": MANIFEST}, True),
    ("babel.gate", {"batch": "lane-t-restricted", "manifest":
                    "graph path5\nsubjects all\n"
                    "transforms symbol_permutation\nseeds 1..1\n"}, False),
    ("babel.gate", {"batch": "lane-t-unknown", "manifest":
                    "graph nope\nsubjects all\ntransforms all\n"
                    "seeds 1..1\n"}, False),
    ("graphapp.runtime", {"ticks": 20}, True),
    ("graphapp.runtime", {"ticks": 5}, True),          # mutation
    ("graphapp.kernels", {"seed": 42}, True),
    ("graphapp.kernels", {"seed": 7}, True),           # mutation
    ("graphapp.merge", {}, True),
    ("lowland.boundary", {}, True),
    ("chimney.pipeline", {"variant": "good"}, True),
    ("chimney.pipeline", {"variant": "mutated"}, True),
    ("chimney.pipeline", {"variant": "oversize"}, True),
    ("chimney.pipeline", {"variant": "empty"}, True),
    ("chimney.exchange", {}, True),
    ("chimney.retrieve", {"query": "zqxj", "rebuild": True}, True),
    ("chimney.retrieve", {"query": "zqxj"}, True),
    ("chimney.retrieve", {"query": "zqxj", "vector": None}, True),
    ("chimney.retrieve", {"query": "  "}, False),      # empty query
    ("chimney.retrieve", {"query": "zqxj", "vector": [1, 0]}, False),
    ("exchange.probe", {"status": 429, "err": ""}, True),
    ("exchange.probe", {"status": 401, "err": ""}, True),
    ("exchange.probe", {"status": 500, "err": ""}, True),
    ("exchange.probe", {"status": 0, "err": "fetch failed: network"}, True),
    ("organeyes.dispatch", {"variant": "none-done"}, True),
    ("organeyes.dispatch", {"variant": "alpha-done"}, True),
    ("organeyes.dispatch", {"variant": "alpha-beta-done"}, True),
    ("organeyes.dispatch", {"variant": "none-done",
                            "dispatched": ["organeyes-a-01-alpha"]}, True),
    ("organeyes.analytics", {"variant": "good"}, True),
    ("organeyes.analytics", {"variant": "empty"}, True),
    ("warroom.pack", {"bundle": {"mission": "m", "known facts": "k",
                                 "evidence": [["E1", "label", "text"]]}},
     True),
    ("warroom.pack", {"bundle": {"mission": "m2"}}, True),  # mutation
    ("warroom.pack", {"bundle": [1, 2]}, False),       # non-dict denial
    ("nope.op", {}, False),                            # unknown op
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


def run_stdin(state):
    proc = subprocess.Popen(
        [sys.executable, str(CDIR / "compute_host.py"),
         "--state", str(state), "serve"],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE,
        stderr=subprocess.PIPE, text=True, env=ENV, cwd=CDIR)
    results = []
    for op, inp, _ in SEQUENCE:
        proc.stdin.write(json.dumps({"op": op, "input": inp}) + "\n")
        proc.stdin.flush()
        results.append(json.loads(proc.stdout.readline()))
    return proc, results


def main():
    for rel, want in PINS.items():
        got = hashlib.sha256((W / rel).read_bytes()).hexdigest()
        check(f"pin {rel}", got == want, got[:12])

    argv_state = TMP / "argv-state"
    stdin_state = TMP / "stdin-state"
    argv = run_argv(argv_state)
    proc, stdin = run_stdin(stdin_state)
    try:
        for i, ((op, inp, want_ok), a, s) in enumerate(
                zip(SEQUENCE, argv, stdin)):
            check(f"step{i} {op} ok={want_ok}",
                  a["ok"] is want_ok and s["ok"] is want_ok,
                  f"argv={a.get('error', a.get('output'))} "
                  f"stdin={s.get('error', s.get('output'))}"[:300])
            check(f"step{i} {op} equal receipt",
                  a["receipt_hash"] == s["receipt_hash"],
                  a["receipt_hash"][:12])
        # Comparator mutations must differ.
        check("184 receipts hash present",
              argv[0]["output"]["gate_verdict"] == "PASS"
              and argv[0]["output"]["total_fails"] == 0)
        check("185 chain+tamper",
              argv[3]["output"]["chain_ok"]
              and argv[3]["output"]["tamper_detected"]
              and argv[3]["receipt_hash"] != argv[4]["receipt_hash"])
        check("186 oracle clean",
              argv[5]["output"]["oracle_mismatches"] == 0
              and argv[5]["output"]["outside_cone_recomputed"] == 0
              and argv[5]["receipt_hash"] != argv[6]["receipt_hash"])
        check("187 grant denials",
              argv[7]["output"]["valid_grant"] == "Accept"
              and "PERMISSION-01" in argv[7]["output"]["expired_grant"]
              and "PERMISSION-01" in argv[7]["output"]["ungranted"])
        check("188 boundary",
              argv[8]["output"]["genuine_proven"]
              and not argv[8]["output"]["empty_evidence_proven"]
              and not argv[8]["output"]["wrong_pin_proven"]
              and argv[8]["output"]["tail_torn"].startswith("TornTail"))
        check("195 pipeline accounting",
              argv[9]["output"]["parse_accounting"]
              and argv[9]["output"]["extract_accounting"]
              and argv[9]["output"]["parse_receipt_verify"]
              and argv[9]["output"]["chunks"] > 0)
        check("196 chunk identity mutation differs",
              argv[9]["output"]["chunk_ids_hash"]
              != argv[10]["output"]["chunk_ids_hash"])
        check("195 oversize quarantined",
              argv[11]["output"]["quarantined_docs"] == 1)
        check("196 exchange bucket denial",
              argv[13]["output"]["acquire"] == [True, True, False])
        check("197 retrieve hybrid",
              "c_both" in argv[14]["output"]["result_ids"]
              and argv[14]["output"]["vec_hits"] > 0
              and argv[15]["output"]["rebuilt"] is False)
        check("202 classify",
              [argv[i]["output"]["class"] for i in (19, 20, 21, 22)]
              == ["RATE_LIMITED", "AUTH_ERROR", "SERVER_ERROR", "NETWORK"])
        check("203 dispatch waves",
              argv[23]["output"]["ready"] == ["organeyes-a-01-alpha"]
              and argv[24]["output"]["ready"] == ["organeyes-a-02-beta"]
              and argv[25]["output"]["ready"] == ["organeyes-b-01-gamma"]
              and argv[26]["output"]["in_flight"]
              == ["organeyes-a-01-alpha"])
        check("204 analytics leverage",
              argv[27]["output"]["leverage_nodes"][0] == "company:acme"
              and argv[27]["output"]["missing_db_rc"] != 0
              and argv[28]["output"]["leverage_rc"] == 2)
        check("232 warroom sections",
              argv[29]["output"]["evidence_index"]
              and argv[29]["output"]["self_audit"]
              and argv[29]["receipt_hash"] != argv[30]["receipt_hash"])

        # SIGKILL restart: durable state survives, babel refuses
        # to overwrite its receipts, ops still serve.
        proc.send_signal(signal.SIGKILL)
        proc.wait(timeout=30)
        check("restart babel receipts durable",
              (stdin_state / "babel-work/receipts/lane-t.jsonl").exists())
        check("restart chimney bucket durable",
              (stdin_state / "chimney-exchange/bucket.json").exists())
        check("restart organeyes db durable",
              (stdin_state
               / "organeyes-analytics/organeyes.db.json").exists())
        proc2 = subprocess.Popen(
            [sys.executable, str(CDIR / "compute_host.py"),
             "--state", str(stdin_state), "serve"],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.PIPE, text=True, env=ENV, cwd=CDIR)
        try:
            for op, inp in [
                    ("babel.gate", {"batch": "lane-t",
                                    "manifest": MANIFEST}),
                    ("graphapp.merge", {}),
                    ("warroom.pack", {"bundle": {"mission": "m"}})]:
                proc2.stdin.write(
                    json.dumps({"op": op, "input": inp}) + "\n")
                proc2.stdin.flush()
                r = json.loads(proc2.stdout.readline())
                if op == "babel.gate":
                    check("restart babel refuse-overwrite denial",
                          r["ok"] is False
                          and "refusing to overwrite" in r["error"],
                          r.get("error", "")[:200])
                else:
                    check(f"restart {op} serves", r["ok"] is True,
                          str(r)[:200])
        finally:
            proc2.kill()
            proc2.wait(timeout=30)
    finally:
        if proc.poll() is None:
            proc.kill()
            proc.wait(timeout=30)
    print(f"LANE-T WIRE {len(CHECKS)}/{len(CHECKS)} PASS")


if __name__ == "__main__":
    main()
