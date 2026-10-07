"""
Compute Governor — the enforcement layer.

MUSE IS A WORKER. THE GOVERNOR OWNS ALLOCATION.
THE VERIFIER OWNS TRUTH. THE LEDGER OWNS HISTORY.

Muse proposes computation; the Governor decides allocation. Proposer
preference is advisory input, never a bypass (test J). Every rejected
candidate carries a standard reason code. The governor self-audits for
under/over-delegation.

Hierarchy: USER/SYSTEM POLICY -> GOVERNOR -> ROUTING ENGINE -> REGISTRY.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

CDIR = Path(__file__).resolve().parent
sys.path.insert(0, str(CDIR))
from contracts import RoutingDecision, TaskFeatures

import router

# RT-C12: maximum govern() re-entry depth. Recursive orchestration
# (operator dispatching sub-tasks back through the router) is bounded.
MAX_GOVERN_DEPTH = 3

# Section 20 — standard rejection reason codes.
REASON_CODES = (
    "HARD_CONSTRAINT",
    "BUDGET_EXCEEDED",
    "INSUFFICIENT_CAPABILITY",
    "LOW_EXPECTED_UTILITY",
    "LATENCY_VIOLATION",
    "AUTHORITY_VIOLATION",
    "INSUFFICIENT_VERIFICATION",
    "UNAVAILABLE",
    "STRATEGIC_RESOURCE_RESERVED",
    "NO_MEASURED_EVIDENCE",
    "UNMAPPED_REASON",
)


def _codify(reason: str) -> str:
    """Map free-text infeasibility reasons to standard codes."""
    for code in REASON_CODES:
        if reason.startswith(code):
            return code
    r = reason.lower()
    if r.startswith("budget:"):
        return "BUDGET_EXCEEDED"
    if "unauthorized" in r or "security class" in r:
        return "AUTHORITY_VIOLATION"
    if "missing measured capability" in r or "cannot characterize" in r:
        return "INSUFFICIENT_CAPABILITY"
    if "task-class incompatible" in r:
        return "HARD_CONSTRAINT"
    # RT-B7: fail closed on unrecognized reasons. A silent default to
    # LOW_EXPECTED_UTILITY hides the true enforcement point from audit.
    return "UNMAPPED_REASON"


def govern(task: TaskFeatures, proposer: str = "muse",
           preference: str | None = None,
           evaluation_time: str | None = None,
           _depth: int = 0) -> dict:
    """
    THE entry point for compute allocation. Muse (or any proposer) calls
    this; the Governor decides. Preference is logged and evaluated as one
    input among many — it never bypasses the routing engine.

    RT-A3: govern() routes through router.decide(), so every governed
    decision carries a replay receipt (decision hash, policy hash,
    capability hash, quota snapshot, evaluation time).

    RT-C12: anti-loop guard. A task that re-enters govern() (operator
    dispatching sub-tasks back through the router) is bounded by
    MAX_GOVERN_DEPTH. No unbounded recursive orchestration.

    Returns the RoutingDecision plus governance metadata and the receipt.
    """
    if _depth >= MAX_GOVERN_DEPTH:
        d = RoutingDecision(
            task_features=task, feasible_sources=[], infeasible={},
            chosen_source=None, strategy="single",
            reason=(f"NO_FEASIBLE_SOURCE: govern recursion depth {_depth} "
                    f">= {MAX_GOVERN_DEPTH} (RT-C12 loop guard)"))
        return {"decision": d, "receipt": None,
                "governance": {"proposer": proposer, "loop_guard": True,
                               "policy": "MUSE_PROPOSES_GOVERNOR_DISPOSES"}}
    receipt = router.decide(task, evaluation_time=evaluation_time)
    decision: RoutingDecision = router.route(
        task, evaluation_time=receipt["evaluation_time"],
        resource_snapshot={"utilization": receipt["quota_before"]["utilization"],
                           "remaining_estimate":
                               receipt["quota_before"]["remaining_estimate"],
                           "used": receipt["quota_before"].get("used")})
    assert decision.chosen_source == receipt["selected_plan"]["source"], \
        "govern/decide divergence — nondeterminism, investigate"

    # Mandatory delegation consideration (spec 6): the candidate set the
    # governor actually evaluated, with a code for every rejection.
    candidates = {}
    for src in decision.feasible_sources:
        candidates[src] = {"considered": True, "code": None}
    for src, reason in decision.infeasible.items():
        candidates[src] = {"considered": True, "code": _codify(reason),
                           "detail": reason}

    # RT-B5: proposer-eliminator detection. If proposer-controlled extras
    # forced a single feasible source, flag it — preference laundering
    # without the preference parameter.
    eliminators = []
    extra = task.extra or {}
    if extra.get("required_capabilities"):
        eliminators.append("required_capabilities")
    if extra.get("characterizes_source"):
        eliminators.append("characterizes_source")
    if extra.get("needs_write"):
        eliminators.append("needs_write")
    proposer_single_source = (len(decision.feasible_sources) == 1
                              and bool(eliminators))

    # Proposer preference handling (test J): advisory, never decisive.
    pref_outcome = "none"
    if preference:
        if decision.chosen_source and preference in decision.chosen_source:
            pref_outcome = "aligned"
        else:
            # Governor evaluated independently and chose otherwise.
            # The preference is recorded and overridden on evidence.
            pref_outcome = "overridden"

    return {
        "decision": decision,
        "receipt": receipt,
        "governance": {
            "proposer": proposer,
            "preference": preference,
            "preference_outcome": pref_outcome,
            "candidates": candidates,
            "proposer_single_source": proposer_single_source,
            "eliminators": eliminators,
            "policy": "MUSE_PROPOSES_GOVERNOR_DISPOSES",
        },
    }


def audit() -> dict:
    """Section 34 — governor self-audit. Indicators, not verdicts."""
    import budget as _b
    qs = _b.quota_state()
    obs_path = CDIR / "routing-observations.jsonl"
    n_obs = 0
    by_source: dict[str, int] = {}
    if obs_path.exists():
        for line in obs_path.read_text().splitlines():
            if not line.strip():
                continue
            try:
                o = json.loads(line)
            except Exception:
                continue
            n_obs += 1
            by_source[o.get("chosen_source", "?")] = \
                by_source.get(o.get("chosen_source", "?"), 0) + 1
    nvidia_share = sum(v for k, v in by_source.items()
                       if k.startswith("nvidia")) / max(n_obs, 1)
    muse_share = sum(v for k, v in by_source.items()
                     if "lucidota-agent" in k) / max(n_obs, 1)
    return {
        "quota_utilization": round(qs["utilization"], 4),
        "quota_remaining_estimate": qs["remaining_estimate"],
        "observations": n_obs,
        "source_share": by_source,
        "indicators": {
            # Underusing NVIDIA?
            "nvidia_underuse": qs["utilization"] < 0.10 and nvidia_share < 0.20,
            # Overusing Muse?
            "muse_overuse": muse_share > 0.70 and nvidia_share < 0.10,
            # Under-delegating? (low source diversity)
            "low_diversity": len(by_source) <= 1 and n_obs >= 10,
        },
        "note": "Indicators trigger review, not automatic action.",
    }


if __name__ == "__main__":
    # Smoke: govern a trivial task with a self-preference; governor decides.
    t = TaskFeatures(task_class="inference", input_size=500,
                     extra={"purpose": "smoke", "value": 0.1})
    g = govern(t, proposer="muse", preference="muse")
    d = g["decision"]
    print("chosen:", d.chosen_source)
    print("preference_outcome:", g["governance"]["preference_outcome"])
    print("reason:", d.reason[:120])
    print("audit:", json.dumps(audit(), indent=1)[:400])
