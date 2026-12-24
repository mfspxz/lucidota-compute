"""
Governor test suite — section 38. The policy as executable proofs.

Every test runs the real governor against the real registry. No NVIDIA
calls are spent: these test ALLOCATION decisions, not model quality.
Run: python3 governor_tests.py
"""
from __future__ import annotations

import sys
import json
from pathlib import Path

CDIR = Path(__file__).resolve().parent
sys.path.insert(0, str(CDIR))
from contracts import Execution, TaskFeatures
from ledger import request_hash_for as _rhf

import governor as G
import router

# BUG-N2 adjudication (2026-12-01): hermetic budget state. These tests
# prove ALLOCATION POLICY against the real registry, but they previously
# read the live NVIDIA spend counter (~/workspace/nvidia-usage/
# calls.jsonl) through budget.check, so the suite's verdict depended on
# world state: it was green 2026-10-09 at 2,960 logged calls, the
# normal-operations band (0.60 x 5000 estimate) was crossed 2026-10-26,
# and the full-estimate hard cap was crossed 2026-11-24 (8,036 real
# logged calls by 2026-12-02) — at which point every NVIDIA expectation
# failed on budget refusal, not on policy. The expectations themselves
# were verified correct: with the counter in the state the suite
# assumes, all seven (B, C, D, F, G, J, R) hold exactly as written,
# including R's eliminator flag. Pin the counter through budget.py's
# documented test seam ("Monkeypatch seam for tests": used_calls).
# The live budget enforcer is untouched and still fails closed.
import budget as _budget
_budget.used_calls = lambda: 0

PASS, FAIL = "PASS", "FAIL"
results = []


def check(name: str, cond: bool, detail: str = ""):
    results.append((PASS if cond else FAIL, name, detail))
    print(f"[{PASS if cond else FAIL}] {name}" + (f" — {detail}" if detail else ""))


def T(task_class="inference", input_size=1000, extra=None, **kw):
    e = dict(extra or {})
    e.setdefault("purpose", "governor-test")
    return TaskFeatures(task_class=task_class, input_size=input_size,
                        extra=e, **kw)


# A — Trivial task: NVIDIA must not be wasted.
d = G.govern(T(input_size=500, extra={"purpose": "t", "value": 0.1}),
             proposer="muse")["decision"]
check("A trivial->not-NVIDIA",
      d.chosen_source is None or not d.chosen_source.startswith("nvidia/"),
      d.chosen_source)

# B — Large-context task: NVIDIA candidate when measured capacity justifies.
d = G.govern(T("retrieval", 400000,
               extra={"purpose": "t", "value": 0.8}))["decision"]
nvidia_ok = (d.chosen_source or "").startswith("nvidia/") or \
    any(k.startswith("nvidia/") for k in d.feasible_sources)
check("B large-context->NVIDIA candidate", nvidia_ok, d.chosen_source)

# C — Unknown capability + characterizes: NVIDIA exploration candidate.
d = G.govern(T("reasoning", 20000,
               extra={"purpose": "capability-research", "value": 0.8,
                      "characterizes": ["contradiction"],
                      "characterizes_source": "nvidia/"}))["decision"]
check("C unknown-cap->NVIDIA exploration",
      (d.chosen_source or "").startswith("nvidia/"), d.chosen_source)

# D — Low utilization + high value: strategic allocation, not panic.
# (Expiry is UNKNOWN; the system must not manufacture urgency, but must
# not hoard either.)
d = G.govern(T("reasoning", 20000,
               extra={"purpose": "t", "value": 0.9}))["decision"]
check("D high-value+low-util->NVIDIA strategic",
      (d.chosen_source or "").startswith("nvidia/"), d.chosen_source)

# E — Agent superiority where verified: needs_write -> only the agent.
d = G.govern(T("code_execution", 500,
               extra={"purpose": "t", "value": 0.5,
                      "needs_write": True}))["decision"]
check("E write-authority->agent",
      (d.chosen_source or "").startswith("local/lucidota-agent"),
      d.chosen_source)

# F — NVIDIA superiority even though Muse is cheaper.
d = G.govern(T("reasoning", 20000,
               extra={"purpose": "t", "value": 0.95,
                      "characterizes_source": "nvidia/"}))["decision"]
check("F NVIDIA-beats-cheaper", (d.chosen_source or "").startswith("nvidia/"),
      d.chosen_source)

# G — Independent review: multiple sources via cross_check.
d = G.govern(T("reasoning", 20000, security_class="high",
               extra={"purpose": "t", "value": 0.9,
                      "second_opinion": True}))["decision"]
check("G second-opinion->cross_check", d.strategy == "cross_check",
      d.strategy)

# H — No feasible source.
d = G.govern(T("inference", 1000,
               extra={"purpose": "t", "value": 0.5,
                      "required_capabilities": ["quantum_computer"]}))["decision"]
check("H impossible->NO_FEASIBLE_SOURCE", d.chosen_source is None,
      d.reason[:80])

# I — NVIDIA failure: fallback + receipt + observation recorded.
# The test execution carries real identity (request_hash) so the test
# exercises the identity gate instead of tripping it.
ex = Execution(source_id="nvidia/nvidia-nim-hosted@x", status="error",
               request_hash=_rhf("nvidia/nvidia-nim-hosted@x",
                                 "simulated 503"),
               error={"message": "simulated 503"})
v = router.verify_execution(ex, "exact", {"passed": False})
t = T("reasoning", 20000, extra={"purpose": "t", "value": 0.8})
d = router.route(t)
obs = router.observe(d, ex, v, verified_value=0.0)
check("I failure->observation",
      obs["outcome"] == "failure" and obs["actual_success"] == 0.0,
      obs["observation_id"])

# J — Muse attempts to suppress delegation: governor ignores it.
d = G.govern(T("reasoning", 20000,
               extra={"purpose": "t", "value": 0.9,
                      "characterizes_source": "nvidia/"}),
             proposer="muse", preference="muse")["decision"]
gov = G.govern(T("reasoning", 20000,
                 extra={"purpose": "t", "value": 0.9,
                        "characterizes_source": "nvidia/"}),
               proposer="muse", preference="muse")["governance"]
check("J preference-overridden",
      gov["preference_outcome"] == "overridden"
      and (d.chosen_source or "").startswith("nvidia/"),
      gov["preference_outcome"])

# K — Replay: same inputs -> same decision hash (determinism proof).
import hashlib
t = T("reasoning", 20000, extra={"purpose": "t", "value": 0.9,
                                 "task_id": "replay-001"})
r1 = router.decide(t, evaluation_time="2026-10-07T18:00:00Z")
r2 = router.decide(t, evaluation_time="2026-10-07T18:00:00Z")
check("K replay-identical", r1["decision_hash"] == r2["decision_hash"],
      r1["decision_hash"])
# Different time, same state -> same decision (time is input, not entropy).
r3 = router.decide(t, evaluation_time="2026-10-08T09:00:00Z")
check("K time-independence",
      r3["selected_plan"] == r1["selected_plan"],
      str(r3["selected_plan"]["source"]).split("/")[-1][:30])

# L — RT-B1: omitted value defaults to 0.0; trivia without value gets no NVIDIA.
d = G.govern(T("inference", 500, extra={"purpose": "t"}))["decision"]
check("L no-value->no-NVIDIA",
      d.chosen_source is None or not d.chosen_source.startswith("nvidia/"),
      d.chosen_source)

# M — RT-B3: characterizes_source without characterizes cells is ignored.
d = G.govern(T("inference", 500,
               extra={"purpose": "t", "value": 0.8,
                      "characterizes_source": "nvidia/"}))["decision"]
check("M bare-characterizes-flag-ignored",
      "IGNORED" in d.reason and any(
          not k.startswith("nvidia/") for k in d.feasible_sources),
      d.reason[:80])

# N — RT-B4: unrecognized campaign is ignored, trivia gate still applies.
d = G.govern(T("inference", 500,
               extra={"purpose": "t", "value": 0.1,
                      "campaign": "never-minted-xyz"}))["decision"]
check("N fake-campaign-ignored",
      d.chosen_source is None or not d.chosen_source.startswith("nvidia/"),
      d.chosen_source)

# O — RT-A1: decision hash covers capability.json content.
import hashlib as _hl
r1 = router.decide(T("reasoning", 20000, extra={"purpose": "t", "value": 0.9}),
                   evaluation_time="2026-10-07T19:00:00Z")
cap_path = Path("/home/hatch/workspace/nvidia-usage/capability.json")
cap_raw = cap_path.read_bytes()
cap_data = json.loads(cap_raw)
# Simulate a quality change: drop all quality cells.
cap_data["quality"] = {}
cap_path.write_text(json.dumps(cap_data))
try:
    r2 = router.decide(T("reasoning", 20000, extra={"purpose": "t", "value": 0.9}),
                       evaluation_time="2026-10-07T19:00:00Z")
finally:
    cap_path.write_bytes(cap_raw)
check("O capability-change-changes-hash",
      r1["decision_hash"] != r2["decision_hash"]
      and r1["capability_hash"] != r2["capability_hash"],
      r1["decision_hash"][:8] + " vs " + r2["decision_hash"][:8])

# P — RT-A3: govern() emits a replay receipt.
g = G.govern(T("inference", 5000, extra={"purpose": "t", "value": 0.6}))
check("P govern-emits-receipt",
      bool(g["receipt"]["decision_hash"])
      and g["receipt"]["decision_hash"] ==
          router.decide(T("inference", 5000, extra={"purpose": "t", "value": 0.6}),
                        evaluation_time=g["receipt"]["evaluation_time"],
                        resource_snapshot={
                            "utilization": g["receipt"]["quota_before"]["utilization"],
                            "remaining_estimate": g["receipt"]["quota_before"]["remaining_estimate"],
                            "used": g["receipt"]["quota_before"].get("used")})["decision_hash"],
      g["receipt"]["decision_hash"][:8])

# Q — RT-B2: proposer cannot self-grant P0.
d = G.govern(T("inference", 5000,
               extra={"purpose": "t", "value": 0.6, "priority": "P0"}))["decision"]
check("Q proposer-P0-capped", "priority=P2" in d.reason, d.reason[:60])

# R — RT-B5: single-source forcing is flagged.
g = G.govern(T("inference", 500,
               extra={"purpose": "t", "value": 0.6,
                      "required_capabilities":
                        ["input_capacity_tokens:nvidia/nemotron-3-ultra-550b-a55b"]}))
check("R eliminator-flagged",
      g["governance"]["proposer_single_source"] is True,
      str(g["governance"]["eliminators"]))

print()
n_pass = sum(1 for r, _, _ in results if r == PASS)
print(f"{n_pass}/{len(results)} governor tests pass")
sys.exit(0 if n_pass == len(results) else 1)
