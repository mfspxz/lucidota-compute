#!/usr/bin/env python3
"""nim296 compute/pipeline rows 236-238/241-250 wire + adversarial
(night lane P): the compute_host composition root over the real
pipeline modules (flags/allocate/workorder/driver/checks/retry/
shadow/dispatch/falsification/code_snapshot/prompts/artifact_cache/
receipt_export). argv `call` + stdin JSONL `serve` over one dispatch,
identical 35-step sequence on fresh state per transport, equal stable
receipt per step, comparator mutations, receipted denials (kill
switch, over-budget reserve, malformed work order, hash-mismatch
check, unknown failure class, shadow allocator crash, unplanned
dispatch, tampered falsification log, code-digest mismatch, prompt
immutability, cache miss), SIGKILL restart with durable allocator /
falsification / cache / gate state. No provider call (no NIM):
shadow governing is the real local governor, driver is dry-run.
State is temp-isolated; live pipeline logs, live quota buckets and
the proof-ledger repo are never touched (falsification anchor is
not applicable to the temp log and says so in anchor_note).
Throwaway envelope key via $PL_SIG_KEY (operator seam).
Run: python3 compute_pipeline_wire_e2e.py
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
TMP = Path(tempfile.mkdtemp(prefix="compute-pipeline-wire-"))
KEY = TMP / "throwaway-key"
KEY.write_text("07" * 32)
ENV = {**os.environ, "PL_SIG_KEY": str(KEY)}
for var in ("PIPELINE_MODE", "PIPELINE_KILL", "PIPELINE_CANARY_SCOPE"):
    ENV.pop(var, None)
CHECKS = []

VALID_WO = ("Objective: Implement widget.\n\nDevelopment rules:\n"
            "- Preserve existing work.\n\n"
            "Goal 1 [inspect]: Inspect interfaces\nRead adapters.\n\n"
            "Goal 2 [implement]: Bounded dispatch\nDepends-On: 1\n")
CONTENT = "synthetic artifact body"
CONTENT_SHA = hashlib.sha256(CONTENT.encode()).hexdigest()
RECORDS = [{"task_id": f"t-{i:03d}", "task_class": "audit",
            "input_size": 10} for i in range(3)]

# (op, input, expect_ok)
SEQUENCE = [
    ("pipeline.flags", {"mode_env": "enforced"}, True),                    # 236
    ("pipeline.flags", {"mode_env": "enforced", "kill_env": "1"}, True),   # 236 kill mutation
    ("pipeline.flags", {"mode_env": "bogus"}, True),                       # 236 unknown -> off
    ("pipeline.allocate_reserve",
     {"task_id": "t1", "attempt_id": "a1", "units": 1,
      "idempotency_key": "k1"}, True),                                     # 237
    ("pipeline.allocate_reserve",
     {"task_id": "t1", "attempt_id": "a1", "units": 1,
      "idempotency_key": "k1"}, True),                                     # 237 idempotent
    ("pipeline.allocate_reserve",
     {"task_id": "t2", "attempt_id": "a2", "units": 1000}, False),         # 237 over budget
    ("pipeline.allocate_snapshot", {}, True),                              # 237
    ("pipeline.workorder_parse", {"text": VALID_WO}, True),                # 238
    ("pipeline.workorder_parse", {"text": "nonsense\n"}, False),           # 238 malformed
    ("pipeline.driver_plan", {"text": VALID_WO}, True),                    # 241
    ("pipeline.driver_plan", {"text": "nonsense\n"}, False),               # 241 malformed
    ("pipeline.checks_compare",
     {"content": CONTENT, "lines": 42}, True),                             # 242
    ("pipeline.checks_compare",
     {"content": CONTENT, "lines": 42,
      "expected_sha256": "0" * 64}, False),                                # 242 hash mismatch
    ("pipeline.retry_next",
     {"failure_class": "RETRYABLE", "attempt": 1, "tier": 3}, True),       # 243
    ("pipeline.retry_next",
     {"failure_class": "POLICY", "attempt": 1, "tier": 3}, True),          # 243 mutation
    ("pipeline.retry_next",
     {"failure_class": "CAPABILITY", "attempt": 1, "tier": 3,
      "task_id": "dead-1"}, True),                                         # 243 dead-letter
    ("pipeline.retry_next",
     {"failure_class": "NOPE", "attempt": 1, "tier": 3}, False),           # 243 unknown class
    ("pipeline.shadow_plan_compare",
     {"records": RECORDS, "cycle": 7, "window_id": "w-host"}, True),       # 244
    ("pipeline.shadow_plan_compare",
     {"records": RECORDS, "cycle": 7, "window_id": "w-host",
      "actual_provider": "gemini",
      "actual_model": "gemini-direct"}, True),                             # 244 provider mutation
    ("pipeline.shadow_plan_compare",
     {"records": ["boom"], "cycle": 8, "window_id": "w-host"}, False),     # 244 allocator crash
    ("pipeline.dispatch_gate", {}, True),                                  # 245 planned
    ("pipeline.dispatch_gate", {"slot_id": "slot-unplanned"}, False),      # 245 unplanned denial
    ("pipeline.dispatch_gate", {}, True),                                  # 245 gate receipt preserved
    ("pipeline.falsification_append",
     {"claim_id": "T1", "severity": "HIGH"}, True),                        # 246
    ("pipeline.falsification_append",
     {"claim_id": "T2", "severity": "LOW"}, True),                         # 246 chain
    ("pipeline.code_snapshot_audit", {}, True),                            # 247
    ("pipeline.code_snapshot_audit",
     {"expected_digest": "0" * 64}, False),                                # 247 digest mismatch
    ("pipeline.prompts_register_pin",
     {"prompt_id": "lane-p-prompt", "version": "1",
      "text": "hello prompt"}, True),                                      # 248
    ("pipeline.prompts_register_pin",
     {"prompt_id": "lane-p-prompt", "version": "1",
      "text": "different text"}, False),                                   # 248 immutability
    ("pipeline.artifact_cache_store",
     {"goal": "goal", "relpath": "a/b.txt", "code_digest": "d" * 64,
      "artifact": "artifact-body"}, True),                                 # 249
    ("pipeline.artifact_cache_lookup",
     {"goal": "goal", "relpath": "a/b.txt", "code_digest": "d" * 64,
      "expect_hit": True}, True),                                          # 249 hit
    ("pipeline.artifact_cache_lookup",
     {"goal": "other goal", "relpath": "a/b.txt",
      "code_digest": "d" * 64, "expect_hit": True}, False),                # 249 miss denial
    ("pipeline.receipt_export",
     {"receipt": {"run_id": "r1", "work_order_sha256": "a" * 64,
                  "materialized": {"copied": []}}}, True),                 # 250
    ("pipeline.receipt_export",
     {"receipt": {"run_id": "r1"}}, False),                                # 250 missing sha
    ("pipeline.flags", {"mode_env": "shadow"}, True),                      # 236 mode mutation
]


def check(name, cond, detail=""):
    CHECKS.append((name, bool(cond)))
    if not cond:
        raise AssertionError(f"{name}: {detail}")


def call(state, op, inp):
    p = subprocess.run(
        [sys.executable, str(CDIR / "compute_host.py"), "--state", str(state),
         "call", "--op", op, "--input", json.dumps(inp)],
        capture_output=True, text=True, env=ENV, timeout=120)
    return p.returncode, json.loads(p.stdout)


class Serve:
    def __init__(self, state):
        self.proc = subprocess.Popen(
            [sys.executable, str(CDIR / "compute_host.py"), "--state",
             str(state), "serve"], stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True, env=ENV)

    def ask(self, op, inp):
        self.proc.stdin.write(json.dumps({"op": op, "input": inp}) + "\n")
        self.proc.stdin.flush()
        return json.loads(self.proc.stdout.readline())

    def kill(self):
        self.proc.send_signal(signal.SIGKILL)
        self.proc.wait(timeout=10)


def main():
    a, b = TMP / "a", TMP / "b"
    serve = Serve(b)
    results_a, results_b = [], []
    for op, inp, expect_ok in SEQUENCE:
        rc, ra = call(a, op, inp)
        rb = serve.ask(op, inp)
        results_a.append(ra)
        results_b.append(rb)
        check(f"{op} ok={expect_ok} argv", ra["ok"] is expect_ok, ra)
        check(f"{op} ok={expect_ok} serve", rb["ok"] is expect_ok, rb)
        check(f"{op} exit code", (rc == 0) is expect_ok, rc)
        check(f"{op} equal receipt both transports",
              ra["receipt_hash"] == rb["receipt_hash"],
              f"{ra['receipt_hash']} != {rb['receipt_hash']}")

    out = [r.get("output") or {} for r in results_a]
    check("236 enforced enabled", out[0]["enabled"] is True, out[0])
    check("236 kill overrides enforced",
          out[1]["killed"] is True and out[1]["enabled"] is False, out[1])
    check("236 unknown mode fails closed to off",
          out[2]["mode"] == "off" and out[2]["enabled"] is False, out[2])
    check("237 reserve held=1", out[3]["held"] == 1, out[3])
    check("237 idempotent reserve does not double-spend",
          out[4]["held"] == 1, out[4])
    check("237 over-budget denial receipted",
          "BUDGET_EXCEEDED" in results_a[5]["error"], results_a[5])
    snap = out[6]["snapshot"]
    check("237 snapshot replay held=1",
          snap[out[3]["pool_id"]]["held"] == 1, snap)
    check("238 workorder goals", out[7]["goals"] == [1, 2], out[7])
    check("241 driver plan allocations",
          out[9]["allocations"] == 3 and out[9]["n_goals"] == 2, out[9])
    check("242 check passed + hash measured",
          out[11]["passed"] is True
          and out[11]["measured"]["content_sha256"] == CONTENT_SHA, out[11])
    check("243 retry_at_tail backoff 30",
          out[13]["action"] == "retry_at_tail"
          and out[13]["backoff_s"] == 30, out[13])
    check("243 policy blocked never retried",
          out[14]["action"] == "blocked", out[14])
    check("243 dead-letter written + read back",
          out[15]["action"] == "dead_letter"
          and out[15]["dead_letters"] == 1, out[15])
    check("244 shadow MATCH x3 receipts verified",
          out[17]["classes"] == ["MATCH"] * 3
          and out[17]["receipts_verified"] == 3
          and out[17]["plan_chain_violations"] == [], out[17])
    check("244 provider mutation -> PROVIDER_DIFF",
          out[18]["classes"] == ["PROVIDER_DIFF"] * 3, out[18])
    check("245 planned dispatch allowed enforced",
          out[20]["allowed"] is True and out[20]["mode"] == "enforced"
          and out[20]["reconcile_ok"] is True, out[20])
    check("245 unplanned denial sealed",
          "UNPLANNED" in results_a[21]["error"], results_a[21])
    check("245 gate receipt count preserved",
          out[22]["gate_receipts"] == 1, out[22])
    check("246 falsification chain seq 1,2 anchor note present",
          out[23]["seq"] == 1 and out[24]["seq"] == 2
          and out[23]["violations"] == []
          and out[23]["anchor_note"] is True, out[23])
    check("247 code snapshot no import drift",
          out[25]["import_drift"] == [] and out[25]["files"] > 50,
          out[25])
    check("248 prompt pin + text round-trip",
          out[27]["text_matches"] is True
          and out[27]["sha256"]
          == hashlib.sha256(b"hello prompt").hexdigest(), out[27])
    check("249 cache store then hit",
          out[29]["hit_before"] is False and out[29]["hit_after"] is True
          and out[30]["hit"] is True
          and out[30]["artifact"] == "artifact-body", out[29])
    check("250 export subjects + predicate",
          out[32]["subjects"] == ["work-order", "run-receipt.json"]
          and "slsa" in out[32]["predicate_type"], out[32])
    check("236 shadow mode mutation differs",
          results_a[34]["receipt_hash"] != results_a[0]["receipt_hash"])

    # Adversarial: tampered falsification log copy is refused (246).
    for state in (a, b):
        log = (state / "falsification.jsonl").read_text()
        rc, r = call(state, "pipeline.falsification_verify",
                     {"content": log.replace("HIGH", "LOWW")})
        check("246 tampered log denial",
              r["ok"] is False and "entry_hash mismatch" in r["error"], r)
    # Adversarial: corrupt cache entry is a miss, never served (249).
    cache_files = list((a / "artifact-cache").glob("*.artifact"))
    check("249 cache file present", len(cache_files) == 1, cache_files)
    cache_files[0].write_bytes(b"corrupted")
    rc, r = call(a, "pipeline.artifact_cache_lookup",
                 {"goal": "goal", "relpath": "a/b.txt",
                  "code_digest": "d" * 64, "expect_hit": True})
    check("249 corrupt cache entry never served", r["ok"] is False, r)

    # SIGKILL restart: durable state preserved on serve transport.
    serve.kill()
    serve2 = Serve(b)
    r = serve2.ask("pipeline.allocate_snapshot", {})
    check("237 allocator held preserved after SIGKILL",
          r["output"]["snapshot"][out[3]["pool_id"]]["held"] == 1, r)
    r = serve2.ask("pipeline.falsification_append",
                   {"claim_id": "T3", "severity": "LOW"})
    check("246 falsification chain continues after SIGKILL",
          r["ok"] and r["output"]["seq"] == 3, r)
    r = serve2.ask("pipeline.artifact_cache_lookup",
                   {"goal": "goal", "relpath": "a/b.txt",
                    "code_digest": "d" * 64, "expect_hit": True})
    check("249 cache hit after SIGKILL",
          r["ok"] and r["output"]["artifact"] == "artifact-body", r)
    r = serve2.ask("pipeline.dispatch_gate", {})
    check("245 gate receipts preserved after SIGKILL",
          r["ok"] and r["output"]["gate_receipts"] == 1, r)
    serve2.kill()

    print(f"compute_pipeline_wire_e2e: "
          f"{sum(ok for _, ok in CHECKS)}/{len(CHECKS)} checks PASS")


if __name__ == "__main__":
    main()
