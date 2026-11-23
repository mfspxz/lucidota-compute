#!/usr/bin/env python3
"""proof_gate.py — adversarial proof battery for gate_runner.py (deterministic).

Constructs synthetic evidence bundles and asserts the gate's verdicts:
1. all valid -> PASS
2. one UNKNOWN gate -> BLOCKED
3. one MISSING gate -> BLOCKED
4. sealed override from UNKNOWN -> PASS (override recorded)
5. override attempting to flip INVALID -> BLOCKED (refused)
6. pinned-SHA disagreement across collectors -> BLOCKED
"""
import json
import os
import subprocess
import sys
import tempfile

GATE = os.path.expanduser("~/workspace/compute/operator-artifacts/track-k/gate_runner.py")
SHA = "a" * 40


def base_bundle(d):
    rec = lambda verdict, **kw: dict(
        pinned_sha=SHA, verdict=verdict, **kw)
    json.dump(rec("PROVEN"), open(f"{d}/secrets.json", "w"))
    json.dump(dict(pinned_sha=SHA,
                   claims=[{"claim": "repository carries license terms",
                            "verdict": "PROVEN"},
                           {"claim": "no blanket Creative-Commons grant covers code",
                            "verdict": "PROVEN"}],
                   license_files=[{"path": "LICENSE", "sha256": "x"}],
                   contributor_count=3),
              open(f"{d}/license.json", "w"))
    json.dump(dict(pinned_sha=SHA, verdict="PROVEN", total_dep_entries=10),
              open(f"{d}/deps.json", "w"))
    json.dump(dict(pinned_sha=SHA, verdict="PROVEN",
                   tool={"build_system": "cargo"}, exit_code=0),
              open(f"{d}/build.json", "w"))


def run_gate(d):
    out = f"{d}/verdict.json"
    p = subprocess.run([sys.executable, GATE, d, "test-repo", "now", out],
                       capture_output=True, text=True)
    assert p.returncode == 0, p.stderr
    return json.load(open(out))


def check(name, cond):
    print(("PASS " if cond else "FAIL ") + name)
    return cond


def main():
    ok = True
    # 1. all valid -> PASS (reviewer override present to satisfy gate 7)
    d = tempfile.mkdtemp()
    base_bundle(d)
    json.dump({"reviewer": "proof-harness", "repo": "test-repo",
               "pinned_sha": SHA, "overrides": []},
              open(f"{d}/reviewer-decision.json", "w"))
    r = run_gate(d)
    ok &= check("1. all-valid -> PASS", r["verdict"] == "PASS")

    # 2. one UNKNOWN -> BLOCKED
    d = tempfile.mkdtemp()
    base_bundle(d)
    json.dump({"reviewer": "proof-harness", "repo": "test-repo",
               "pinned_sha": SHA, "overrides": []},
              open(f"{d}/reviewer-decision.json", "w"))
    json.dump(dict(pinned_sha=SHA, verdict="UNKNOWN",
                   reason="timed out"), open(f"{d}/build.json", "w"))
    r = run_gate(d)
    ok &= check("2. one UNKNOWN -> BLOCKED",
                r["verdict"] == "BLOCKED" and
                any(f["gate"] == "build_test" for f in r["findings"]))

    # 3. one MISSING -> BLOCKED
    d = tempfile.mkdtemp()
    base_bundle(d)
    json.dump({"reviewer": "proof-harness", "repo": "test-repo",
               "pinned_sha": SHA, "overrides": []},
              open(f"{d}/reviewer-decision.json", "w"))
    os.remove(f"{d}/deps.json")
    r = run_gate(d)
    ok &= check("3. one MISSING -> BLOCKED",
                r["verdict"] == "BLOCKED" and
                any(f["gate"] == "dependencies" for f in r["findings"]))

    # 4. override from UNKNOWN -> PASS, override recorded
    d = tempfile.mkdtemp()
    base_bundle(d)
    json.dump(dict(pinned_sha=SHA, verdict="UNKNOWN",
                   reason="no manifests"), open(f"{d}/deps.json", "w"))
    json.dump({"reviewer": "proof-harness", "repo": "test-repo",
               "pinned_sha": SHA,
               "overrides": [{"gate": "dependencies",
                              "reason": "zero-dependency repo, verified by tree walk",
                              "risk_accepted": "none"}]},
              open(f"{d}/reviewer-decision.json", "w"))
    r = run_gate(d)
    ok &= check("4. override UNKNOWN->PASS recorded",
                r["verdict"] == "PASS" and
                "dependencies" in r["overrides_applied"])

    # 5. override of INVALID refused -> BLOCKED
    d = tempfile.mkdtemp()
    base_bundle(d)
    json.dump(dict(pinned_sha=SHA, verdict="DISPROVEN", tier1_hits=2),
              open(f"{d}/secrets.json", "w"))
    json.dump({"reviewer": "proof-harness", "repo": "test-repo",
               "pinned_sha": SHA,
               "overrides": [{"gate": "history_secrets",
                              "reason": "reviewer says it is fine",
                              "risk_accepted": "all of it"}]},
              open(f"{d}/reviewer-decision.json", "w"))
    r = run_gate(d)
    ok &= check("5. override of INVALID refused -> BLOCKED",
                r["verdict"] == "BLOCKED" and
                "history_secrets" not in r["overrides_applied"])

    # 6. SHA disagreement -> BLOCKED
    d = tempfile.mkdtemp()
    base_bundle(d)
    json.dump({"reviewer": "proof-harness", "repo": "test-repo",
               "pinned_sha": SHA, "overrides": []},
              open(f"{d}/reviewer-decision.json", "w"))
    json.dump(dict(pinned_sha="b" * 40, verdict="PROVEN",
                   tool={"build_system": "cargo"}, exit_code=0),
              open(f"{d}/build.json", "w"))
    r = run_gate(d)
    ok &= check("6. SHA disagreement -> BLOCKED",
                r["verdict"] == "BLOCKED" and
                any(f["gate"] == "pinned_commit" for f in r["findings"]))

    print("ALL GREEN" if ok else "FAILURES PRESENT")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
