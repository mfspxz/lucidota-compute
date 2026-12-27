#!/usr/bin/env python3
"""nim296 rows 222/235/239/240/251/252 wire + adversarial + crash
(night lane S): compute_host composition root over the real owner
modules (budget, burn, pipeline partition/worker/wave_reconcile/
live_adapters). argv `call` + stdin JSONL `serve`, identical
sequence on fresh state per transport, equal stable receipt per
step, comparator mutations, receipted denials (unclassified spend,
band-spent reserve, corrupt budget, malformed work order, i64 goal,
forbidden worker response, worker timeout/malformed/tier-mismatch,
live-adapter raise/error-status/outside-raw/malformed), SIGKILL
restart with durable budget backlog / burn status / worker
artifact / wave register / live-usage accounting.

No provider call (no NIM): burn runs its dry-run pipeline adapter,
live adapters run through their documented fake `_generate` seam
(live provider path unexercised, residual kept), ai-router flip is
the unreachable-health deregister path. State is temp-isolated:
live nvidia-usage, live queue/dispatch/usage logs, the operator
ledger and the proof-ledger repo are never touched.
Run: python3 compute_rows222_235_239_240_251_252_wire_e2e.py
"""
import json
import os
import signal
import subprocess
import sys
import tempfile
from pathlib import Path

CDIR = Path(__file__).resolve().parent
TMP = Path(tempfile.mkdtemp(prefix="compute-lane-s-wire-"))
ENV = {**os.environ}
for var in ("PIPELINE_MODE", "PIPELINE_KILL", "PIPELINE_CANARY_SCOPE"):
    ENV.pop(var, None)
CHECKS = []

WO = ("Objective: Implement widget.\n\nDevelopment rules:\n"
      "- Preserve existing work.\n\n"
      "Goal 1 [inspect]: Inspect interfaces\nRead adapters.\n\n"
      "Goal 2 [implement]: Bounded dispatch\nDepends-On: 1\n")
REGISTER = ("## D1 wave7 HIGH standing\n## D2 wave7 LOW RESOLVED\n"
            "## D3 wave6 HIGH standing\n")
FALS = ('{"entry":{"kind":"fix-claim","evidence_verdict":"PROVEN",'
        '"scope":"s1","note":"wave7"}}\n'
        '{"entry":{"kind":"claim","note":"wave7"}}\n')

SEQUENCE = [
    # row 222 budget
    ("budget.configure", {"estimate": 100, "used": 10, "quality": {}}, True),
    ("budget.check", {"extra": {"purpose": "production"}}, True),
    ("budget.check", {"extra": {}}, False),                      # unclassified
    ("budget.configure", {"estimate": 100, "used": 70}, True),
    ("budget.check", {"extra": {"purpose": "production"}}, False),  # band spent
    ("budget.check", {"extra": {"purpose": "production",
                                "reserve": "capability_research"}}, False),
    # ^ unminted reserve string does not unlock the band
    ("budget.check", {"extra": {"purpose": "production",
                                "reserve": "capability_research",
                                "reserve_authorized_by": "governor"}}, True),
    ("budget.quota", {}, True),
    ("budget.boost", {"extra": {"value": 0.1}}, True),           # trivial: 0
    ("budget.boost", {"extra": {"value": 0.9,
                                "characterizes": ["arithmetic"]}}, True),
    ("budget.propose", {"description": "host work", "value": 0.8,
                        "characterizes": ["needle"]}, True),
    ("budget.suggest", {}, True),
    ("budget.configure", {"estimate": None, "used": 5}, True),   # cap UNKNOWN
    ("budget.check", {"extra": {"purpose": "production"}}, True),
    ("budget.configure", {"corrupt": True, "used": 0}, True),
    ("budget.check", {"extra": {"purpose": "production"}}, False),  # fail closed
    ("budget.configure", {"estimate": 100, "used": 70}, True),
    # row 235 burn
    ("burn.pipeline_cycle", {"text": WO}, True),
    ("burn.pipeline_cycle", {"text": WO, "mode_env": "off"}, True),  # legacy
    ("burn.pipeline_cycle", {"text": WO, "kill_env": "1"}, True),    # killed
    ("burn.pipeline_cycle", {"text": "nonsense\n"}, False),          # malformed
    ("burn.status", {"cycle": 3}, True),                             # paused 0.70
    ("budget.configure", {"estimate": 100, "used": 10}, True),
    ("burn.status", {"cycle": 4}, True),                             # resumed
    ("burn.ai_router_flip", {}, True),                               # unreachable
    # row 239 partition
    ("pipeline.partition", {"text": WO}, True),
    ("pipeline.partition", {"text": WO.replace("widget", "gadget")}, True),
    ("pipeline.partition", {"pw": {
        "schema": "x", "work_order_id": "wo-1", "objective": "o",
        "development_rules": "r",
        "goals": [{"n": 2 ** 63, "type": "generic", "title": "t",
                   "body": "b", "depends_on": [], "group": None,
                   "done_when": None}]}}, False),                    # i64 guard
    # row 240 worker
    ("pipeline.worker_run", {}, True),
    ("pipeline.worker_run", {"task_id": "task-host-2",
                             "response": {"authority": "self"}}, True),
    ("pipeline.worker_run", {"task_id": "task-host-3", "elapsed": 99,
                             "timeout_s": 30}, True),
    ("pipeline.worker_run", {"task_id": "task-host-4",
                             "scenario": "malformed"}, True),
    ("pipeline.worker_run", {"task_id": "task-host-5",
                             "scenario": "exception"}, True),
    ("pipeline.worker_run", {"alloc_tier": 2}, False),               # tier mismatch
    # row 251 wave reconcile
    ("pipeline.wave_reconcile", {"wave": 7, "register": REGISTER,
                                 "falsification": FALS}, True),
    ("pipeline.wave_reconcile", {"wave": 99}, True),                 # mutation
    # row 252 live adapters (fake _generate seam, 0 provider calls)
    ("pipeline.live_adapter", {"provider": "gemini"}, True),
    ("pipeline.live_adapter", {"provider": "deepseek",
                               "artifact_text": "ds prose"}, True),
    ("pipeline.live_adapter", {"provider": "gemini",
                               "scenario": "raise"}, False),
    ("pipeline.live_adapter", {"provider": "deepseek",
                               "scenario": "error_status"}, False),
    ("pipeline.live_adapter", {"provider": "gemini",
                               "scenario": "outside_raw"}, False),
    ("pipeline.live_adapter", {"provider": "gemini",
                               "scenario": "malformed"}, False),
    ("pipeline.live_adapter", {"provider": "nope"}, False),
]

RESTART = [
    ("budget.suggest", {}, True),
    ("burn.status", {"cycle": 9}, True),
    ("pipeline.wave_reconcile", {"wave": 7}, True),
    ("pipeline.live_adapter", {"provider": "gemini",
                               "artifact_text": "after restart"}, True),
    ("pipeline.worker_run", {"task_id": "task-host-restart"}, True),
]


def check(name, cond, detail=""):
    CHECKS.append((name, bool(cond)))
    if not cond:
        raise AssertionError(f"{name}: {detail}")


def call(state, op, inp):
    p = subprocess.run(
        [sys.executable, str(CDIR / "compute_host.py"), "--state",
         str(state), "call", "--op", op, "--input", json.dumps(inp)],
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


def run_sequence(a, serve, sequence, label):
    results_a, results_b = [], []
    for op, inp, expect_ok in sequence:
        rc, ra = call(a, op, inp)
        rb = serve.ask(op, inp)
        results_a.append(ra)
        results_b.append(rb)
        check(f"{label} {op} ok={expect_ok} argv", ra["ok"] is expect_ok, ra)
        check(f"{label} {op} ok={expect_ok} serve", rb["ok"] is expect_ok, rb)
        check(f"{label} {op} exit code", (rc == 0) is expect_ok, rc)
        check(f"{label} {op} equal receipt both transports",
              ra["receipt_hash"] == rb["receipt_hash"],
              f"{ra['receipt_hash']} != {rb['receipt_hash']}")
    return results_a


def main():
    a, b = TMP / "a", TMP / "b"
    serve = Serve(b)
    res = run_sequence(a, serve, SEQUENCE, "seq")
    out = [r.get("output") or {} for r in res]
    check("222 allowed in band", out[1]["allowed"] is True, out[1])
    check("222 unclassified denial",
          "purpose missing" in res[2]["error"], res[2])
    check("222 band-spent denial",
          "normal-operations band spent" in res[4]["error"], res[4])
    check("222 unminted reserve denial",
          "normal-operations band spent" in res[5]["error"], res[5])
    check("222 minted reserve allowed",
          out[6]["category"] == "capability_research", out[6])
    check("222 quota utilization", out[7]["quota"]["utilization"] == 0.7,
          out[7])
    check("222 trivial boost zero", out[8]["boost"] == 0.0, out[8])
    check("222 value+info boost", out[9]["boost"] > 0, out[9])
    check("222 suggest backlog", out[11]["backlog"] == ["host work"],
          out[11])
    check("222 cap UNKNOWN allowed", "cap UNKNOWN" in out[13]["reason"],
          out[13])
    check("222 corrupt budget fail-closed",
          "refusing closed" in res[15]["error"], res[15])
    check("235 pipeline cycle passed 3",
          out[17]["path"] == "pipeline"
          and out[17]["counts"]["passed"] == 3, out[17])
    check("235 mode off legacy", out[18]["path"] == "legacy", out[18])
    check("235 kill legacy", out[19]["path"] == "legacy"
          and out[19]["flags"]["killed"] is True, out[19])
    check("235 malformed workorder denial",
          "PipelineWorkorderError" in res[20]["error"], res[20])
    check("235 budget guard paused",
          out[21]["nvidia_paused"]["paused"] is True, out[21])
    check("235 budget guard resumed",
          out[23]["nvidia_paused"]["paused"] is False, out[23])
    check("235 ai-router unreachable deregistered",
          out[24]["registered"] is False
          and "OFF" in out[24]["msg"], out[24])
    check("239 partition 1 t3 + 1 t2",
          out[25]["t3_units"] == 1 and out[25]["t2_bundles"] == 1
          and out[25]["standalone"] == [True, False], out[25])
    check("239 partition mutation moves hash",
          out[25]["partition_hash"] != out[26]["partition_hash"],
          (out[25], out[26]))
    check("239 i64 denial", "outside i64" in res[27]["error"], res[27])
    check("240 worker completed + receipt verifies",
          out[28]["terminal_state"] == "completed"
          and out[28]["receipt_verified"] == []
          and out[28]["artifact_exists"] is True, out[28])
    check("240 receipt tamper detected",
          out[28]["tamper_violations"] == ["artifact_sha256_mismatch"],
          out[28])
    check("240 forbidden response rejected",
          out[29]["terminal_state"] == "failed"
          and out[29]["violations"] == ["authority"], out[29])
    check("240 timeout terminal",
          out[30]["terminal_state"] == "timeout", out[30])
    check("240 malformed adapter failed",
          out[31]["terminal_state"] == "failed"
          and "adapter_malformed" in out[31]["failure_reason"], out[31])
    check("240 adapter exception failed",
          out[32]["terminal_state"] == "failed"
          and "adapter_exception" in out[32]["failure_reason"], out[32])
    check("240 tier mismatch denial",
          "tier" in res[33]["error"], res[33])
    check("251 wave7 separate counts",
          out[34]["new_defects"]["total"] == 2
          and out[34]["verified_closures"]["fix_claim_proven"] == 1
          and out[34]["standing_high"] == 2
          and out[34]["unknown_claims"] == 1
          and out[34]["md_has_separate_counts"] is True, out[34])
    check("251 wave99 empty mutation",
          out[35]["new_defects"]["total"] == 0
          and out[35]["md_sha256"] != out[34]["md_sha256"], out[35])
    check("252 gemini success + usage logged",
          out[36]["artifact_text"] == "live artifact"
          and out[36]["usage_log_lines"] == 1
          and out[36]["usage_status"] == "success", out[36])
    check("252 deepseek success",
          out[37]["artifact_text"] == "ds prose"
          and out[37]["usage_log_lines"] == 2, out[37])
    check("252 raise denial (429 hard stop)",
          "429" in res[38]["error"], res[38])
    check("252 error-status denial",
          "fake provider error" in res[39]["error"], res[39])
    check("252 outside-raw denial",
          "outside the adapter raw dir" in res[40]["error"], res[40])
    check("252 malformed denial",
          "non-dict" in res[41]["error"], res[41])

    # SIGKILL restart: durable state survives on both transports.
    serve.kill()
    serve2 = Serve(b)
    res2 = run_sequence(a, serve2, RESTART, "restart")
    out2 = [r.get("output") or {} for r in res2]
    check("restart budget backlog preserved",
          out2[0]["backlog"] == ["host work"], out2[0])
    check("restart burn status cycle",
          out2[1]["cycle"] == 9
          and out2[1]["nvidia_paused"]["paused"] is False, out2[1])
    check("restart wave register preserved",
          out2[2]["new_defects"]["total"] == 2, out2[2])
    # 2 successes + 4 failure lines (one line per call) + restart success
    check("restart live usage accounting preserved",
          out2[3]["usage_log_lines"] == 7, out2[3])
    check("restart worker completes",
          out2[4]["terminal_state"] == "completed", out2[4])
    serve2.kill()
    print(f"PASS {len(CHECKS)}/{len(CHECKS)} checks "
          f"(rows 222/235/239/240/251/252, state {TMP})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
