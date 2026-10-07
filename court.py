"""
Court — the constitutional DONE gate.

"DONE" is not a statement a worker is permitted to make. DONE is a state
the system must establish.

There is NO mark_done() in this file, anywhere in compute/, or anywhere in
the workspace. Agents issue REQUEST_COMPLETION_REVIEW. The court derives
status from evidence: derive_status(evidence, policy).

Verdicts: ESTABLISHED | NOT_ESTABLISHED | DISPROVEN | UNKNOWN.
Never "looks good". Absent required evidence -> UNKNOWN (court cannot
repair evidence). Contradictory evidence -> UNKNOWN or DISPROVEN.
"""
from __future__ import annotations

import json
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

CDIR = Path(__file__).resolve().parent
FALSIFICATION_LEDGER = CDIR / "falsification.jsonl"
CLAIMS_PATH = CDIR / "claims.jsonl"

VERDICTS = ("ESTABLISHED", "NOT_ESTABLISHED", "DISPROVEN", "UNKNOWN")

# Classification -> required gates (constitution sections 6-7).
# Gates: contract, tests, adversarial, boundaries, independent, dogfood,
# benchmark, security, recovery, reproducible, evidence_complete.
REQUIRED_GATES = {
    0: ("contract", "tests", "evidence_complete"),
    1: ("contract", "tests", "evidence_complete"),
    2: ("contract", "tests", "adversarial", "reproducible", "evidence_complete"),
    3: ("contract", "tests", "adversarial", "boundaries", "reproducible",
        "evidence_complete"),
    4: ("contract", "tests", "adversarial", "boundaries", "independent",
        "dogfood", "recovery", "reproducible", "evidence_complete"),
    5: ("contract", "tests", "adversarial", "boundaries", "independent",
        "dogfood", "security", "recovery", "reproducible", "evidence_complete"),
    6: ("contract", "tests", "adversarial", "boundaries", "independent",
        "dogfood", "benchmark", "security", "recovery", "reproducible",
        "evidence_complete"),
    7: ("contract", "tests", "adversarial", "boundaries", "independent",
        "dogfood", "benchmark", "security", "recovery", "reproducible",
        "evidence_complete", "two_clean_runs"),
    8: ("contract", "tests", "adversarial", "boundaries", "independent",
        "dogfood", "benchmark", "security", "recovery", "reproducible",
        "evidence_complete", "two_clean_runs", "formal_where_feasible"),
}


@dataclass
class Claim:
    claim_id: str
    subject: str
    actor: str
    version: str
    scope: str
    statement: str
    classification: int  # 0-8
    contract: dict = field(default_factory=dict)
    falsification_conditions: list = field(default_factory=list)
    created_at: str = ""

    def __post_init__(self):
        assert 0 <= self.classification <= 8, "classification 0-8"
        assert self.falsification_conditions, \
            "a claim without falsification conditions is incomplete"
        if not self.created_at:
            self.created_at = time.strftime("%Y-%m-%dT%H:%M:%SZ",
                                            time.gmtime())


def file_claim(claim: Claim) -> dict:
    rec = {"claim_id": claim.claim_id, "subject": claim.subject,
           "actor": claim.actor, "version": claim.version,
           "scope": claim.scope, "statement": claim.statement,
           "classification": claim.classification, "contract": claim.contract,
           "falsification_conditions": claim.falsification_conditions,
           "created_at": claim.created_at, "status": "CLAIMED"}
    with open(CLAIMS_PATH, "a") as f:
        f.write(json.dumps(rec) + "\n")
    return rec


def derive_status(evidence: dict, policy: dict | None = None) -> dict:
    """
    THE DONE EQUATION. evidence maps gate -> True (pass) | False (fail/disproven)
    | None (unknown). policy: {"classification": int}.

    Returns {"verdict": ..., "blocking": [...], "unknowns": [...]}.
    This is the ONLY path to a completion state. There is no mark_done().
    """
    classification = (policy or {}).get("classification", 2)
    required = REQUIRED_GATES.get(classification, REQUIRED_GATES[2])
    blocking, unknowns = [], []
    disproven = False
    for gate in required:
        v = evidence.get(gate)
        if v is False:
            blocking.append(gate)
            if gate in ("contract",):
                disproven = True
        elif v is None:
            unknowns.append(gate)
    if disproven:
        verdict = "DISPROVEN"
    elif blocking:
        verdict = "NOT_ESTABLISHED"
    elif unknowns:
        # Court cannot repair evidence: absent required evidence -> UNKNOWN.
        verdict = "UNKNOWN"
    else:
        verdict = "ESTABLISHED"
    return {"verdict": verdict, "classification": classification,
            "required_gates": list(required), "blocking": blocking,
            "unknowns": unknowns,
            "policy": "derive_status(evidence, policy)"}


def request_completion_review(claim_id: str, evidence: dict,
                              policy: dict | None = None) -> dict:
    """
    What agents call instead of DECLARE_DONE. Returns RUNNING_ADVERSARIAL_GATE
    while gates are open, then the court's verdict. Never returns DONE.
    """
    result = derive_status(evidence, policy)
    open_gates = result["blocking"] + result["unknowns"]
    return {"claim_id": claim_id,
            "state": "RUNNING_ADVERSARIAL_GATE" if open_gates else "GATE_COMPLETE",
            "verdict": result["verdict"],
            "open_gates": open_gates,
            "detail": result}


def record_falsification(claim_id: str, attack_id: str, attacker: str,
                         method: str, observed_result: str,
                         severity: str, evidence: str = "",
                         status: str = "OPEN") -> dict:
    """Every important claim gets a falsification record. A successful attack
    becomes permanent institutional knowledge (I25)."""
    rec = {"claim_id": claim_id, "attack_id": attack_id, "attacker": attacker,
           "method": method, "observed_result": observed_result,
           "severity": severity, "evidence": evidence, "status": status,
           "recorded_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    # Chain into the tamper-evident log (war-001-c1).
    try:
        import integrity as _integrity
        return _integrity.append_chained(FALSIFICATION_LEDGER, rec)
    except Exception:
        with open(FALSIFICATION_LEDGER, "a") as f:
            f.write(json.dumps(rec) + "\n")
        return rec


def falsifications(claim_id: str | None = None,
                   status: str | None = None) -> list[dict]:
    if not FALSIFICATION_LEDGER.exists():
        return []
    out = []
    for line in FALSIFICATION_LEDGER.read_text().splitlines():
        if not line.strip():
            continue
        try:
            r = json.loads(line)
        except Exception:
            continue
        if claim_id and r.get("claim_id") != claim_id:
            continue
        if status and r.get("status") != status:
            continue
        out.append(r)
    return out


if __name__ == "__main__":
    # The constitutional proof: there is no mark_done anywhere.
    import subprocess
    hits = subprocess.run(
        ["grep", "-rn", "mark_done", str(Path.home() / "workspace"),
         "--include=*.py"], capture_output=True, text=True).stdout.strip()
    print("mark_done occurrences:", "NONE — constitution holds" if not hits else hits)
    # Demo: a claim with one open gate cannot be DONE.
    print(request_completion_review(
        "demo-001",
        {"contract": True, "tests": True, "adversarial": None,
         "evidence_complete": True},
        {"classification": 2}))
