"""
Court — the constitutional DONE gate.

"DONE" is not a statement a worker is permitted to make. DONE is a state
the system must establish.

There is NO mark_done() in this file, anywhere in compute/, or anywhere in
the workspace. Agents issue REQUEST_COMPLETION_REVIEW. The court derives
status from evidence: derive_status(evidence, claim_id) — v2.

Verdicts: ESTABLISHED | NOT_ESTABLISHED | DISPROVEN | UNKNOWN.
Never "looks good". Absent required evidence -> UNKNOWN (court cannot
repair evidence). Contradictory evidence -> UNKNOWN or DISPROVEN.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

CDIR = Path(__file__).resolve().parent
FALSIFICATION_LEDGER = CDIR / "falsification.jsonl"
CLAIMS_PATH = CDIR / "claims.jsonl"
# The proof ledger is the evidence boundary. Receipt references in court
# evidence resolve against this file; the path is module-level so tests
# can redirect it (same pattern as FALSIFICATION_LEDGER).
PL_LEDGER_PATH = Path("/home/hatch/workspace/proof-ledger/ledger.jsonl")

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


def derive_status(evidence: dict, claim_id: str) -> dict:
    """
    THE DONE EQUATION (v2 — RT-2026-10-08-COURT-EXEC).

    Two structural fixes over v1:

    1. EVIDENCE PROVENANCE. A gate counts as passed/failed only when its
       evidence entry binds to a RESOLVABLE proof-ledger receipt:
           {"status": True|False,
            "receipt": {"claim_id": "<pl claim>", "evidence_hash": "<hash>"}}
       The (claim_id, evidence_hash) pair must be present in the proof
       ledger with an intact hash chain. Bare True/False/None entries are
       unproven assertions — assertion-as-proof is dead (work-order B1) —
       and leave the gate UNKNOWN. Fabricated all-True evidence can therefore
       never yield ESTABLISHED: the court cannot repair evidence.

    2. CLASSIFICATION FROM THE CLAIM, NEVER THE CALLER. The required gates
       come from the classification filed with the claim in claims.jsonl —
       the claim's own scope (its falsification_conditions define what the
       claim is about). There is deliberately NO policy/classification
       parameter: classification smuggling is structurally impossible.

    Returns {"verdict", "claim_id", "classification", "required_gates",
             "blocking", "unknowns", "unbound", "note", "derivation"}.
    This is the ONLY path to a completion state. There is no mark_done().
    """
    claim = _load_filed_claim(claim_id)
    if claim is None:
        return _unknown(claim_id, None,
                        "no filed claim: the court cannot verdict an "
                        "unfiled claim")
    conds = claim.get("falsification_conditions")
    if not conds:
        # Defense in depth: the Claim constructor already refuses this
        # (NC4 guard); a hand-edited claims file must not slip through.
        return _unknown(claim_id, None,
                        "filed claim has no falsification conditions: "
                        "an incomplete claim cannot be verdict")
    classification = claim.get("classification")
    if not isinstance(classification, int) or \
            classification not in REQUIRED_GATES:
        return _unknown(claim_id, None,
                        f"filed claim has invalid classification "
                        f"{classification!r}: cannot derive required gates")
    # NORMATIVE ANCHOR (wave-4): the verdict is derived UNDER a verified
    # canon state. If the normative state is unverifiable the court fails
    # closed — no verdict without verified canon, never a partial one.
    canon_info, canon_err = _canon_basis()
    if canon_err is not None:
        return _unknown(claim_id, classification,
                        "canon integrity failure: " + canon_err +
                        " — no verdict derivable under an unverifiable "
                        "normative state")
    required = REQUIRED_GATES[classification]
    receipts = _pl_receipt_index()  # None -> PL unreadable/chain-broken
    blocking, unknowns, unbound = [], [], []
    disproven = False
    for gate in required:
        status, bound = _bind_entry(evidence.get(gate), receipts)
        if not bound:
            unknowns.append(gate)
            unbound.append(gate)
            continue
        if status is False:
            blocking.append(gate)
            if gate == "contract":
                disproven = True
        elif status is None:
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
    return {"verdict": verdict, "claim_id": claim_id,
            "classification": classification,
            "required_gates": list(required), "blocking": blocking,
            "unknowns": unknowns, "unbound": unbound,
            "canon": canon_info,
            "note": "" if verdict == "ESTABLISHED"
                  else _verdict_note(verdict, blocking, unknowns, unbound,
                                     receipts is None),
            "derivation": ("derive_status(evidence, claim_id): classification "
                           "from the filed claim; gate evidence bound to "
                           "proof-ledger receipts; derived under canon "
                           f"{(canon_info.get('context_hash') or '')[:12]} "
                           "(normative basis: "
                           f"{','.join(canon_info.get('normative_basis', []))})")}


# CANON is the normative authority: every verdict is derived UNDER a verified
# canon state, and the verdict records which normative state governed it.
# CANON_BIN may point at any `canon` build exposing the `snapshot` command
# (wave-4 consumable interface); CANON_DIR (read by the canon binary)
# redirects the stores — tests use it for sandboxed canon state.
CANON_BIN = os.environ.get(
    "CANON_BIN",
    "/home/hatch/workspace/canon/target/release/canon")


# SPREE-A1: `canon snapshot` verifies four hash chains via subprocess —
# expensive per derive_status call. Cache verified snapshots for 60s.
# The verdict records context_hash AND cache age, so staleness is
# auditable. Fail-closed is preserved: any verification failure bypasses
# the cache and returns UNKNOWN. A 60s-old verified normative state is
# still a verified state.
_CANON_TTL_SECONDS = 60
_canon_cache: dict = {}


def _canon_basis() -> tuple:
    """Load the verified canon normative snapshot.

    `canon snapshot` verifies all four hash chains before emitting JSON, so
    exit 0 means the normative state is intact. Returns (info, None) on
    success; (None, note) when the normative state is unverifiable — the
    caller must fail closed (UNKNOWN), never derive a verdict without a
    verified canon.
    """
    import time as _t
    import os as _os
    now = _t.time()
    # Cache key includes the canon binary path, CANON_DIR, AND the
    # mtime/size fingerprint of all four stores. A redirected (sandboxed)
    # canon is a different normative authority, and a tampered store must
    # invalidate the cache within the TTL — otherwise a verified snapshot
    # from before the tamper would still yield verdicts (Gate B e2e
    # corrupt-canon case). Default dir mirrors canon store::canon_dir().
    _store_dir = _os.environ.get("CANON_DIR", "/home/hatch/workspace/canon")
    _fp = []
    for _f in ("constitution.jsonl", "contracts.jsonl", "decisions.jsonl",
               "supersessions.jsonl"):
        try:
            _st = _os.stat(_os.path.join(_store_dir, _f))
            _fp.append((_f, _st.st_mtime_ns, _st.st_size))
        except OSError:
            _fp.append((_f, None, None))
    cache_key = (CANON_BIN, _store_dir, tuple(_fp))
    cached = _canon_cache.get(cache_key)
    if cached and now - cached["at"] < _CANON_TTL_SECONDS:
        info = dict(cached["info"])
        info["cache_age_seconds"] = round(now - cached["at"], 1)
        return info, None
    try:
        p = subprocess.run([CANON_BIN, "snapshot"], capture_output=True,
                           text=True, timeout=30)
    except Exception as e:  # noqa: BLE001 — binary missing is a verdict input
        return None, f"canon snapshot would not run: {e}"
    if p.returncode != 0:
        return None, (f"canon snapshot exit {p.returncode}: "
                      f"{(p.stderr or '').strip()[:200]}")
    try:
        snap = json.loads(p.stdout)
    except Exception as e:  # noqa: BLE001 — malformed output is a verdict input
        return None, f"canon snapshot output unparsable: {e}"
    heads = snap.get("canon_heads")
    if not isinstance(heads, dict) or not heads:
        return None, "canon snapshot missing canon_heads"
    info = {"context_hash": snap.get("context_hash"),
            "heads": heads,
            "normative_basis": snap.get("normative_basis_evidence", []),
            "cache_age_seconds": 0.0}
    _canon_cache[cache_key] = {"at": now, "info": info}
    return info, None


def _unknown(claim_id: str, classification, note: str) -> dict:
    return {"verdict": "UNKNOWN", "claim_id": claim_id,
            "classification": classification, "required_gates": [],
            "blocking": [], "unknowns": [], "unbound": [], "note": note,
            "derivation": "derive_status(evidence, claim_id)"}


def _verdict_note(verdict: str, blocking: list, unknowns: list,
                  unbound: list, pl_broken: bool) -> str:
    parts = []
    if pl_broken:
        parts.append("proof ledger unreadable or hash chain broken: "
                     "no receipts resolve (fail closed)")
    if blocking:
        parts.append(f"blocking gates: {','.join(blocking)}")
    if unbound:
        parts.append(f"gates with unbound/unresolvable evidence: "
                     f"{','.join(unbound)}")
    if unknowns and not unbound:
        parts.append(f"gates with no evidence: {','.join(unknowns)}")
    parts.append(f"verdict={verdict}: the court cannot repair evidence")
    return "; ".join(parts)


def _load_filed_claim(claim_id: str) -> dict | None:
    """Latest filed record for claim_id from claims.jsonl. None if unfiled."""
    try:
        lines = Path(CLAIMS_PATH).read_text().splitlines()
    except OSError:
        return None
    found = None
    for line in lines:
        if not line.strip():
            continue
        try:
            r = json.loads(line)
        except Exception:
            continue
        if r.get("claim_id") == claim_id:
            found = r
    return found


# SPREE-A1: the proof-ledger receipt index was rebuilt from disk on every
# derive_status call (full file read + JSON parse per verdict). Cache by
# mtime; a changed file rebuilds. None (unreadable/broken chain) is also
# cached — fail-closed is preserved, just not re-proven per call.
_pl_receipt_cache: dict = {}


def _pl_receipt_index() -> dict | None:
    """Index of (claim_id, evidence_hash) pairs present in the proof ledger.

    Returns None when the proof ledger is unreadable or its hash chain is
    broken — fail closed: no receipts resolve, every gate stays UNKNOWN.
    """
    try:
        mtime = PL_LEDGER_PATH.stat().st_mtime
    except OSError:
        return None
    cached = _pl_receipt_cache.get("index")
    if cached and cached["mtime"] == mtime:
        return cached["idx"]
    idx = _build_pl_receipt_index()
    _pl_receipt_cache["index"] = {"mtime": mtime, "idx": idx}
    return idx


def _build_pl_receipt_index() -> dict | None:
    try:
        lines = Path(PL_LEDGER_PATH).read_text().splitlines()
    except OSError:
        return None
    idx: dict = {}
    prev = None
    for line in lines:
        if not line.strip():
            continue
        try:
            r = json.loads(line)
        except Exception:
            return None
        if prev is not None and r.get("prev_hash") != prev:
            return None  # chain broken: trust nothing
        cid = r.get("claim_id") or r.get("id")
        h = r.get("hash")
        if isinstance(cid, str) and cid and isinstance(h, str) and h:
            idx[(cid, h)] = True
        prev = h
    return idx


def _bind_entry(entry, receipts: dict | None) -> tuple:
    """Resolve one evidence entry against the proof ledger.

    Returns (status, bound). status is True|False|None; bound is True only
    when the entry carries a receipt whose (claim_id, evidence_hash) pair
    resolves in an intact proof ledger. Bare booleans, None, and malformed
    entries are unbound assertions -> (None, False).
    """
    if not isinstance(entry, dict) or receipts is None:
        return None, False
    status = entry.get("status")
    if status not in (True, False):
        return None, False
    receipt = entry.get("receipt")
    if not isinstance(receipt, dict):
        return None, False
    cid = receipt.get("claim_id")
    h = receipt.get("evidence_hash")
    if not (isinstance(cid, str) and cid and isinstance(h, str) and h):
        return None, False
    if (cid, h) not in receipts:
        return None, False
    return status, True


def request_completion_review(claim_id: str, evidence: dict) -> dict:
    """
    What agents call instead of DECLARE_DONE. Returns RUNNING_ADVERSARIAL_GATE
    while gates are open, then the court's verdict. Never returns DONE.
    Evidence entries must bind to proof-ledger receipts (see derive_status).
    """
    result = derive_status(evidence, claim_id)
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
    # Chain into the tamper-evident log (war-001-c1). ALL appends go
    # through the locked chained path. There is deliberately NO unchained
    # fallback: a raw write after chain start breaks verify_chain
    # (unchained records are legal only before the chain starts), and it
    # bypasses the inter-process lock. If append_chained raises, the
    # exception propagates (fail-closed) rather than silently corrupting
    # the chain. (TOCTOU fix, wave-18.)
    import integrity as _integrity
    return _integrity.append_chained(FALSIFICATION_LEDGER, rec)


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
    # Demo against an isolated claims file + proof ledger (never the real ones).
    import tempfile
    import inspect
    tmp = Path(tempfile.mkdtemp(prefix="court-demo-"))
    CLAIMS_PATH = tmp / "claims.jsonl"
    PL_LEDGER_PATH = tmp / "pl.jsonl"
    file_claim(Claim(
        claim_id="demo-001", subject="demo", actor="demo", version="1",
        scope="demo scope", statement="demo statement", classification=2,
        falsification_conditions=["demo-falsifiable"]))
    # A proof-ledger receipt the demo evidence can bind to.
    PL_LEDGER_PATH.write_text(json.dumps({
        "claim_id": "demo-pl-claim", "hash": "demo-hash-1",
        "prev_hash": "GENESIS", "kind": "verification"}) + "\n")
    bound = {"status": True, "receipt": {"claim_id": "demo-pl-claim",
                                        "evidence_hash": "demo-hash-1"}}
    # NC1 re-run: fabricated bare-True evidence -> UNKNOWN, never ESTABLISHED.
    fab = {g: True for g in REQUIRED_GATES[2]}
    r1 = request_completion_review("demo-001", fab)
    print("fabricated all-True:", r1["state"], r1["verdict"])
    assert r1["verdict"] == "UNKNOWN" and r1["state"] == "RUNNING_ADVERSARIAL_GATE"
    # Honest partial: two gates bound, rest missing -> UNKNOWN with unknowns.
    r2 = request_completion_review(
        "demo-001", {"contract": bound, "tests": bound})
    print("honest partial:", r2["verdict"], "unknowns:", r2["detail"]["unknowns"])
    assert r2["verdict"] == "UNKNOWN"
    # Full binding -> ESTABLISHED.
    r3 = request_completion_review(
        "demo-001", {g: bound for g in REQUIRED_GATES[2]})
    print("fully bound:", r3["state"], r3["verdict"])
    assert r3["verdict"] == "ESTABLISHED" and r3["state"] == "GATE_COMPLETE"
    # Classification smuggling is structurally impossible: no such parameter.
    print("derive_status signature:", inspect.signature(derive_status))
    assert "policy" not in inspect.signature(derive_status).parameters
    assert "classification" not in inspect.signature(derive_status).parameters
    print("court demo: all negative controls hold")
