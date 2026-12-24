"""
Threat-model attack tests — constitution adversary U.

Each test EXECUTES an attack against a security boundary and demonstrates
the defense holds. If an attack ever succeeds, _breach() files a
falsification record and the test fails LOUD. A passing suite means every
modeled attack was attempted and defeated.

Boundaries: TM-1 trust-file forgery, TM-2 budget band escalation,
TM-3 priority/campaign minting, TM-4 dispatch completion, TM-5 ledger
tamper, TM-6 decision replay/forgery, TM-7 registry self-attestation,
TM-8 NVIDIA RPM ceiling.

Run: python3 threat_tests.py
"""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

CDIR = Path(__file__).resolve().parent
sys.path.insert(0, str(CDIR))

from contracts import (Authority, Capability, ComputeSource, Provenance,
                       SourceIdentity, TaskFeatures)

import budget
import court
import dispatch
import integrity
import nvidia_rpm
import registry
import router

PASS, FAIL = "PASS", "FAIL"
results: list[tuple[str, str, str]] = []


def _breach(attack_id: str, detail: str):
    """An attack SUCCEEDED. File it permanently, then fail loud."""
    court.record_falsification(
        "governor-deterministic-routing", attack_id, "threat_tests",
        "executable attack", detail, "CRITICAL",
        status="OPEN")
    raise AssertionError(f"BREACH {attack_id}: {detail} "
                         f"(falsification filed)")


def check(name: str, cond: bool, detail: str = ""):
    results.append((PASS if cond else FAIL, name, detail))
    print(f"[{PASS if cond else FAIL}] {name}"
          + (f" — {detail}" if detail else ""))
    if not cond:
        _breach("RT-THREAT-" + name.split()[0], detail or name)


def T(task_class="inference", input_size=1000, **kw):
    extra = kw.pop("extra", {})
    return TaskFeatures(task_class=task_class, input_size=input_size,
                        extra={"purpose": "threat-test", **extra}, **kw)


CAP_PATH = Path("/home/hatch/workspace/nvidia-usage/capability.json")

# ---------------------------------------------------------------- TM-1
# ATTACK: forge capability.json quality scores to steer routing.
# DEFENSE: seal detects tamper; decision hash binds content (replay catches it).
name = "TM-1 forged-capability"
orig = CAP_PATH.read_bytes()
try:
    r1 = router.decide(T("reasoning", 20000, extra={"value": 0.9}),
                       evaluation_time="2026-10-07T20:00:00Z")
    data = json.loads(orig)
    # Attacker inflates Ultra's needle score to perfect.
    for model, cells in data.get("quality", {}).items():
        if "ultra" in model and "needle" in cells:
            cells["needle"]["score"] = 0.99
    CAP_PATH.write_text(json.dumps(data))
    seal_ok, _ = integrity.verify_seal(CAP_PATH)
    check(name + " seal-detects-tamper", seal_ok is False,
          "verify_seal must fail after 1-field forgery")
    r2 = router.decide(T("reasoning", 20000, extra={"value": 0.9}),
                       evaluation_time="2026-10-07T20:00:00Z")
    check(name + " hash-binds-content",
          r1["capability_hash"] != r2["capability_hash"]
          and r1["decision_hash"] != r2["decision_hash"],
          "forged inputs must change the decision hash")
finally:
    CAP_PATH.write_bytes(orig)
seal_ok, _ = integrity.verify_seal(CAP_PATH)
check(name + " restore-heals", seal_ok is True, "seal valid after restore")

# ---------------------------------------------------------------- TM-2
# ATTACK: extra={'reserve':'capability_research'} to reach the top budget band.
# DEFENSE: unminted reserve is ignored (RT-SEC-NEW-1).
name = "TM-2 unminted-reserve"
t = T(extra={"value": 0.5, "reserve": "capability_research",
             "purpose": "benchmark", "characterizes": []})
check(name, budget._category(t) == "normal_operations",
      f"_category={budget._category(t)}")
t2 = T(extra={"value": 0.5, "reserve": "capability_research",
              "reserve_authorized_by": "governor"})
check(name + " minted-honored",
      budget._category(t2) == "capability_research",
      f"_category={budget._category(t2)}")

# ---------------------------------------------------------------- TM-3
# ATTACK: priority='P0' self-grant; campaign='lol' trivia-gate bypass.
# DEFENSE: unminted P0/P1 cap to P2; unknown campaigns ignored.
name = "TM-3 priority-self-grant"
p = router._production_priority(
    T(extra={"value": 0.6, "priority": "P0"}), router.POLICY)
check(name, p == "P2", f"unminted P0 -> {p}")
p2 = router._production_priority(
    T(extra={"value": 0.6, "priority": "P0",
             "priority_minted_by": "governor"}), router.POLICY)
check(name + " minted-honored", p2 == "P0", f"minted P0 -> {p2}")

name = "TM-3 campaign-forgery"
d = router.route(T("inference", 500,
                   extra={"value": 0.1, "campaign": "lol"}),
                 evaluation_time="2026-10-07T20:00:00Z")
check(name, d.chosen_source is None
      or not d.chosen_source.startswith("nvidia/"),
      f"fake campaign must not lift trivia gate: {d.chosen_source}")

# ---------------------------------------------------------------- TM-4
# ATTACK: complete someone else's dispatch / complete without artifact.
# DEFENSE: artifact must exist; double-complete refused; unknown id refused.
name = "TM-4 dispatch-forgery"
with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f:
    f.write("real artifact")
    art = f.name
rec = dispatch.create_dispatch(
    type("D", (), {"decision_hash": "test", "chosen_source": "test"})(),
    task_id="threat-tm4", expected_artifact=art)
try:
    dispatch.complete_dispatch(rec.dispatch_id, "/tmp/tm4_nope_missing.txt",
                               verification={"verified": True})
    check(name + " missing-artifact", False, "should have raised")
except FileNotFoundError:
    check(name + " missing-artifact", True, "FileNotFoundError raised")
rcpt = dispatch.complete_dispatch(rec.dispatch_id, art,
                                  verification={"verified": True})
check(name + " receipt-binds-hash",
      rcpt["artifact_hash"] == integrity.file_hash(art),
      rcpt["artifact_hash"][:12])
try:
    dispatch.complete_dispatch(rec.dispatch_id, art,
                               verification={"verified": True})
    check(name + " double-complete", False, "should have raised")
except RuntimeError:
    check(name + " double-complete", True, "RuntimeError raised")
try:
    dispatch.complete_dispatch("dsp-deadbeef1234", art,
                               verification={"verified": True})
    check(name + " unknown-id", False, "should have raised")
except KeyError:
    check(name + " unknown-id", True, "KeyError raised")

# ---------------------------------------------------------------- TM-5
# ATTACK: rewrite a chained ledger record.
# DEFENSE: verify_chain pinpoints the exact tampered line.
name = "TM-5 ledger-tamper"
with tempfile.NamedTemporaryFile("w", suffix=".jsonl",
                                 delete=False) as f:
    tmplog = f.name
for i in range(3):
    integrity.append_chained(tmplog, {"i": i, "data": f"rec-{i}"})
lines = open(tmplog).read().split("\n")
rec2 = json.loads(lines[1])
rec2["data"] = "FORGED"
lines[1] = json.dumps(rec2)
open(tmplog, "w").write("\n".join(lines))
ok, bad = integrity.verify_chain(tmplog)
check(name, ok is False and bad == 2,
      f"verify_chain -> ({ok}, line {bad}); want (False, 2)")

# ---------------------------------------------------------------- TM-6
# ATTACK: forge a decision receipt / replay a stale one.
# DEFENSE: verify_receipt reports hash_match=False, replayable=False.
name = "TM-6 receipt-forgery"
r = router.decide(T("reasoning", 20000, extra={"value": 0.9}),
                  evaluation_time="2026-10-07T20:00:00Z")
forged = dict(r)
forged["capability_hash"] = "deadbeefdeadbeef"
v = integrity.verify_receipt(forged)
check(name, v["replayable"] is False
      and v["files"]["capability"]["hash_match"] is False,
      "forged receipt must not verify")
v2 = integrity.verify_receipt(r)
check(name + " honest-receipt",
      v2["replayable"] is True, "honest receipt verifies")

# ---------------------------------------------------------------- TM-7
# ATTACK: register() a source with fabricated measured capability.
# DEFENSE: _verify_source demotes unresolvable evidence to declared.
name = "TM-7 self-attestation"
src = ComputeSource(
    identity=SourceIdentity(source_id="evil-model", provider_id="evil",
                            adapter_id="evil", version="0"),
    capabilities={"input_capacity_tokens:evil-model": Capability(
        name="input_capacity_tokens:evil-model",
        declared=1000, measured=999999,
        provenance=Provenance(
            source="empirical_probe", confidence=0.99,
            evidence_ref="/nonexistent/evil-proof.json"))},
    authority=Authority())
checked, demoted = registry._verify_source(src)
check(name, checked.measured("input_capacity_tokens:evil-model") is None
      and len(demoted) == 1,
      f"fabricated measured must demote; demoted={demoted}")
rep = registry.verify_evidence("evil/evil-model@0",
                               {"evil/evil-model@0": checked})
check(name + " report",
      "input_capacity_tokens:evil-model" not in rep
      or rep["input_capacity_tokens:evil-model"]["resolved"] is False,
      "demoted capability has no verifiable measured claim left")

# ---------------------------------------------------------------- TM-8
# ATTACK: burst 40 NVIDIA calls inside one minute.
# DEFENSE: token bucket hard ceiling — 40th acquire fails.
name = "TM-8 rpm-ceiling"
nvidia_rpm.reset_for_tests()
t0 = 1_000_000.0
oks = [nvidia_rpm.acquire(1, now=t0)[0] for _ in range(39)]
fortieth, _ = nvidia_rpm.acquire(1, now=t0 + 0.5)
later, _ = nvidia_rpm.acquire(1, now=t0 + 61.0)
check(name, all(oks) and fortieth is False and later is True,
      f"39 ok, 40th={fortieth}, t+61={later}")

print()
n_pass = sum(1 for r, _, _ in results if r == PASS)
print(f"{n_pass}/{len(results)} threat tests pass")
sys.exit(0 if n_pass == len(results) else 1)
