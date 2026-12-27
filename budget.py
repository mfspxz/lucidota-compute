"""
Scarce-budget enforcer for the compute router.

Enforces the NVIDIA scarce-compute budget (~/workspace/nvidia-usage/budget.json):
every call needs a classification and a purpose, and non-emergency calls may
never touch the emergency reserve.

Budget model (estimate = provider_budget_estimate; null = cap UNKNOWN):
  bands are stacked bottom-up, ceilings are cumulative spend limits:
    [0.0, 0.6)  normal_operations       ceiling 0.60
    [0.6, 0.8)  catastrophic_debugging  ceiling 0.80
    [0.8, 0.9)  final_architecture      ceiling 0.90
    [0.9, 1.0)  capability_research     ceiling 1.00
  A call of category C is allowed iff used < ceiling(C) * estimate.
  Nothing is allowed at or beyond the full estimate (fail closed).

Caveat: spend is tracked with a single global counter (calls.jsonl), so
per-band strict accounting is impossible. The enforced invariant is the
important one: unprivileged categories cannot enter the reserve.

The 5000 is an UNVERIFIED estimate (see budget.json notes). It is never
treated as authoritative capacity — only as the governor for spending.

Operator ruling (2026-12-01, via main chat): the authorized NVIDIA cap
is UNKNOWN. While budget.json carries provider_budget_estimate = null,
check() enforces classification and counter integrity only — no
estimate-based refusal (no hard cap, no band ceilings; the bands above
are fractions of an estimate and apply only when one is in force).
Eligible work is sent when ready; the provider's own rate-limit
responses (402/429, handled at the RPM limiter and the client) are the
capacity signal — back off on those and only those.
"""
from __future__ import annotations

import json
from pathlib import Path

COMPUTE_DIR = Path(__file__).resolve().parent
BUDGET_JSON = Path.home() / "workspace/nvidia-usage/budget.json"
CALLS_JSONL = Path.home() / "workspace/nvidia-usage/calls.jsonl"
QUALITY_JSON = Path.home() / "workspace/nvidia-usage/capability.json"

# Category -> cumulative spend ceiling as a fraction of the estimate.
CEILINGS = {
    "normal_operations": 0.60,
    "catastrophic_debugging": 0.80,
    "final_architecture": 0.90,
    "capability_research": 1.00,
}

# Purposes that count as capability research (spend from the research band).
RESEARCH_PURPOSES = {
    "capability-probe",
    "capability-probe-phase2",
    "capability_research",
    "probe",
    "benchmark",
    "pilot-benchmark",
}


def _load_budget() -> dict:
    with open(BUDGET_JSON) as f:
        return json.load(f)


def estimate() -> int | None:
    """The provider budget estimate, or None when the cap is UNKNOWN.

    Operator ruling (2026-12-01): the authorized NVIDIA cap is UNKNOWN —
    budget.json carries null, and no estimate-based refusal applies.
    A missing key still raises (callers fail closed on unreadable
    budgets); null is a deliberate value, not an error."""
    raw = _load_budget()["provider_budget_estimate"]
    return None if raw is None else int(raw)


def used_calls() -> int:
    """Count spent calls from the provider call log. Monkeypatch seam for tests."""
    if not CALLS_JSONL.exists():
        return 0
    n = 0
    with open(CALLS_JSONL) as f:
        for line in f:
            if line.strip():
                n += 1
    return n


def remaining_estimate() -> int | None:
    """Estimated calls remaining; None when the cap is UNKNOWN (operator
    ruling 2026-12-01 — remaining is undefined without a cap).
    Fail closed: 0 when the budget is unreadable."""
    try:
        est = estimate()
        if est is None:
            return None
        return max(0, est - used_calls())
    except (OSError, ValueError, KeyError):
        return 0


def _is_nvidia(source_id: str) -> bool:
    return "nvidia" in (source_id or "").lower()


def _category(task) -> str:
    """Classify the call's spend category from task extras.
    RT-B6 + RT-SEC-NEW-1: the reserve/emergency bands are authority-gated.
    A bare extra['reserve']='capability_research' string no longer unlocks
    the top band — reserve requires governor minting
    (reserve_authorized_by='governor'), exactly like P0/P1 priority.
    Unminted research purpose still requires characterizes cells."""
    extra = getattr(task, "extra", None) or {}
    purpose = str(extra.get("purpose", "") or "")
    reserve = str(extra.get("reserve", "") or "")
    emergency = bool(extra.get("emergency", False))
    minted = extra.get("reserve_authorized_by") == "governor"
    chars = [c for c in (extra.get("characterizes") or [])
             if c in QUALITY_TASKS]
    if minted:
        if emergency or reserve == "catastrophic_debugging":
            return "catastrophic_debugging"
        if reserve == "final_architecture":
            return "final_architecture"
        if reserve == "capability_research":
            return "capability_research"
    if purpose in RESEARCH_PURPOSES and chars:
        return "capability_research"
    return "normal_operations"


def check(source_id: str, task, used: int | None = None) -> tuple[bool, str]:
    """
    Enforce the scarce budget. Returns (allowed, reason).
    Non-NVIDIA sources are not scarce: always allowed.
    RT-A2: used_calls may be injected (single quota read per decision);
    otherwise read live. RT-C11: the read is guarded — failure closes.
    """
    if not _is_nvidia(source_id):
        return True, "no scarce budget"

    try:
        budget = _load_budget()
        raw_est = budget["provider_budget_estimate"]
        est = None if raw_est is None else int(raw_est)
    except (OSError, ValueError, KeyError) as e:
        return False, f"budget unreadable, refusing closed: {e}"

    # Rule (a): every call must be classified with a real purpose.
    if task is None:
        return False, "refused: no task (unclassified call)"
    task_class = getattr(task, "task_class", "") or ""
    extra = getattr(task, "extra", None) or {}
    purpose = str(extra.get("purpose", "") or "")
    if not task_class or task_class == "UNCLASSIFIED":
        return False, "refused: task_class missing or UNCLASSIFIED"
    if not purpose or purpose == "UNCLASSIFIED":
        return False, "refused: purpose missing or UNCLASSIFIED in task.extra"

    try:
        n_used = used if used is not None else used_calls()
    except (OSError, ValueError) as e:
        return False, f"refused: spend counter unreadable, closed: {e}"
    if est is None:
        # Operator ruling (2026-12-01): cap UNKNOWN. No estimate-based
        # refusal — no hard cap and no band ceilings (bands are fractions
        # of an estimate; none is in force). Classification (rule a) and
        # counter integrity above still enforce. Capacity is governed by
        # the provider's own 402/429 responses (RPM limiter / client).
        return True, (f"allowed: provider cap UNKNOWN (operator ruling "
                      f"2026-12-01); {n_used} calls logged; capacity "
                      f"governed by provider rate-limit responses")
    if n_used >= est:
        return False, f"refused: budget exhausted ({n_used}/{est} estimated)"

    category = _category(task)
    ceiling = CEILINGS[category] * est
    if n_used >= ceiling:
        if category == "normal_operations":
            return False, (
                f"refused: normal-operations band spent ({n_used}/{est}); "
                f"last 40% is reserved (debugging/architecture/research)")
        return False, (
            f"refused: {category} band spent ({n_used}/{est} estimated)")

    return True, (f"allowed: {n_used}/{est} used (estimate), "
                  f"category={category}")


def budget_lock():
    """RT-C9: inter-process lock for the check->execute window. The governed
    execution path (execute_with_fallback) holds this across route+execute
    so rapid sequential decisions cannot overshoot a band."""
    import fcntl
    lock_path = COMPUTE_DIR / "budget.lock"
    fh = open(lock_path, "w")
    fcntl.flock(fh, fcntl.LOCK_EX)
    return fh


def record_call(source_id: str) -> None:
    """No-op: calls.jsonl is the counter. Kept as the router's call-site hook."""
    return None


# ---------------------------------------------------------------------------
# Quota burn policy — strategic spending, not conservation.
#
# Doctrine: NVIDIA credits are production resources. Unused credits that
# expire (or are never usable) have no value. The router must NOT conserve
# scarce credits merely because another source is cheaper. It spends when
# spending produces production value or capability information.
#
# Expiry evidence: NONE published. No deadline is manufactured; the
# utilization term is gentle, not panicked. Hoarding is still a bug.

QUALITY_TASKS = ["arithmetic", "needle", "codebugs", "instruction",
                 "contradiction", "constraints", "unanswerable", "canary"]

# Minimum production value for a task to earn strategic spend.
# Below this bar, with no information value, trivial work never burns quota.
VALUE_BAR = 0.30


def _load_quality() -> dict:
    cap = QUALITY_JSON
    if not cap.exists():
        return {}
    try:
        return json.loads(cap.read_text()).get("quality", {})
    except Exception:
        return {}


def quota_state() -> dict:
    """remaining_quota x time_remaining x expected_information_value.
    time_remaining is UNKNOWN — no published expiry; never invented."""
    est = estimate()
    used = used_calls()
    if est is None:
        # Cap UNKNOWN (operator ruling 2026-12-01): remaining is
        # undefined -> None; cap_status carries that truth. utilization
        # is reported as 0.0 solely as a numeric compat value for
        # consumers that compare it (router waste-avoidance, burn band
        # guard): 0.0 is the value that never holds eligible work back,
        # which is what the ruling requires. It is NOT a measured
        # fraction of any cap.
        return {
            "estimate": None,
            "used": used,
            "remaining_estimate": None,
            "utilization": 0.0,
            "cap_status": "UNKNOWN",
            "expiry": "UNKNOWN",
            "expiry_evidence": "none published; ToS confirms trial may end, no date",
        }
    return {
        "estimate": est,
        "used": used,
        "remaining_estimate": max(0, est - used),
        "utilization": (used / est) if est else 1.0,
        "cap_status": "ESTIMATE_IN_FORCE",
        "expiry": "UNKNOWN",
        "expiry_evidence": "none published; ToS confirms trial may end, no date",
    }


def information_value(task) -> tuple[float, str]:
    """
    Expected capability-information from spending on this task.
    task.extra['characterizes'] = list of quality-task names this execution
    would measure. Each currently-unmeasured (model, task) cell = +0.10.
    """
    chars = (task.extra or {}).get("characterizes", []) if task else []
    # RT-B6: only real quality-task names mint information value.
    chars = [c for c in chars if c in QUALITY_TASKS]
    if not chars:
        return 0.0, "characterizes nothing new"
    quality = _load_quality()
    models = list(quality.keys()) or ["nvidia/nemotron-3-super-120b-a12b",
                                      "nvidia/nemotron-3-ultra-550b-a55b"]
    n_new = sum(1 for m in models
                for t in chars if t not in quality.get(m, {}))
    return round(0.10 * n_new, 2), f"{n_new} unmeasured cells"


def strategic_boost(source_id: str, task) -> tuple[float, str]:
    """
    Burn-policy boost to a scarce source's expected utility.
    Returns (boost, explanation). Zero for trivial work — the policy is
    spend-on-value, never spend-to-consume-quota.
    """
    if not _is_nvidia(source_id):
        return 0.0, "not a scarce source"
    extra = task.extra or {}
    value = float(extra.get("value", 0.0))
    info, info_why = information_value(task)
    if value < VALUE_BAR and info == 0.0:
        return 0.0, (f"below value bar ({value:.2f} < {VALUE_BAR}): "
                     "trivial work never earns strategic spend")
    qs = quota_state()
    # Utilization term: underutilized quota gains strategic value.
    # Gentle — no expiry evidence, so no panic curve.
    util_boost = round(0.10 * value, 2) if qs["utilization"] < 0.5 else 0.0
    boost = round(0.20 * value + info + util_boost, 2)
    return boost, (f"production {0.20 * value:.2f} + info {info:.2f} "
                   f"({info_why}) + utilization {util_boost:.2f}")


def suggest_quota_work() -> dict:
    """
    The router's periodic question: 'what valuable work should we spend
    this resource on?' Unmeasured capability cells first (information
    value), then the standing production backlog (none tracked yet).
    """
    qs = quota_state()
    quality = _load_quality()
    models = list(quality.keys()) or ["nvidia/nemotron-3-super-120b-a12b",
                                      "nvidia/nemotron-3-ultra-550b-a55b"]
    suggestions = []
    for t in QUALITY_TASKS:
        missing = [m.split("/")[-1][:12] for m in models
                   if t not in quality.get(m, {})]
        if missing:
            suggestions.append({
                "kind": "characterize",
                "task": t,
                "models_missing": missing,
                "info_value": round(0.10 * len(missing), 2),
                "why": f"unmeasured quality cell ({t}); fills the router's "
                       f"evidence gap for upcoming production",
            })
    # Production backlog hook: tasks the operator flags as quota-worthy.
    backlog_path = COMPUTE_DIR / "quota_backlog.jsonl"
    backlog = []
    if backlog_path.exists():
        for line in backlog_path.read_text().splitlines():
            line = line.strip()
            if line:
                try:
                    backlog.append(json.loads(line))
                except Exception:
                    pass
    return {
        "remaining_estimate": qs["remaining_estimate"],
        "utilization": round(qs["utilization"], 3),
        "expiry": qs["expiry"],
        "suggestions": suggestions,
        "production_backlog": backlog,
        "note": "1,843 unused calls is hoarding, not optimization. "
                "Spend on production value or information value.",
    }


def propose_quota_work(description: str, value: float,
                       characterizes: list | None = None) -> dict:
    """Operator flags production work as quota-worthy. Appended to backlog."""
    rec = {"description": description, "value": value,
           "characterizes": characterizes or [],
           "proposed_at": __import__("time").strftime("%Y-%m-%dT%H:%M:%SZ",
                                                      __import__("time").gmtime())}
    with open(COMPUTE_DIR / "quota_backlog.jsonl", "a") as f:
        f.write(json.dumps(rec) + "\n")
    return rec
