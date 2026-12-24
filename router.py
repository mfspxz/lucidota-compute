"""
Deterministic compute router — policy engine, not a model.

DECISION = F(task, source_registry, resource_state, policy, evidence,
             production_queue, evaluation_time)

Same inputs -> same decision. Always. No random(), no temperature, no LLM
judgment, no unordered iteration in the selection path. Time is injected,
never read from inside the logic.

Lexicographic ranking (boring on purpose):
  1. HARD CONSTRAINT SATISFACTION  (feasibility filter)
  2. PRODUCTION PRIORITY           (P0..P5, lower better)
  3. VERIFIED PRODUCTIVE VALUE     (evidence first, then measured quality)
  4. RESOURCE-WASTE AVOIDANCE      (use-it-or-lose-it, never for trivia)
  5. VERIFICATION STRENGTH         (can the candidate fulfill the strategy)
  6. COMPLETION TIME               (policy latency classes, documented)
  7. RESOURCE COST                 (free < scarce)
  8. STABLE TIE-BREAKER            (source_id ASC)

POLICY_VERSION is bumped on any ranking change. Decisions carry a hash
for replay.
"""
from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path

CDIR = Path(__file__).resolve().parent
sys.path.insert(0, str(CDIR))
from contracts import (Execution, Receipt, RoutingDecision, RoutingObservation,
                       TaskFeatures, Verification)

import registry as reg
import integrity

POLICY_VERSION = "gov-1.1"

CAPABILITY_JSON = Path("/home/hatch/workspace/nvidia-usage/capability.json")

# Policy configuration. Versioned with the policy; never a model decision.
POLICY = {
    "version": POLICY_VERSION,
    # value -> production priority (explicit override via task.extra['priority'])
    "priority_bands": [(0.8, "P1"), (0.5, "P2"), (0.3, "P3"), (0.0, "P4")],
    "priority_order": {"P0": 0, "P1": 1, "P2": 2, "P3": 3, "P4": 4, "P5": 5},
    # Waste avoidance: utilization below this counts as underutilized.
    "waste_utilization_threshold": 0.5,
    # Trivia bar: waste-avoidance credit never applies below this value.
    "value_bar": 0.3,
    # Presumption bar/lift (burn policy, now expressed lexicographically
    # via waste avoidance + priority rather than EU boosts).
    "latency_class": {  # documented estimates, not measurements —
        # EXCEPT local/litebox-linux-userland, measured 2026-10-08
        # (trivial executions 1-11ms via liteboxd; ENF/PERF bench)
        "local/local-subprocess": 0,
        "local/litebox-linux-userland": 1,
        "ai-router/ai-router-free": 1,
        "nvidia/nvidia-nim-hosted": 2,
        "local/lucidota-agent": 3,
    },
    "scarce_prefixes": ("nvidia/",),
}

TASK_QUALITY_MAP = {
    "reasoning": ["arithmetic", "needle"],
    "retrieval": ["needle"],
    "code_generation": ["codebugs"],
    "debugging": ["codebugs"],
    "instruction": ["instruction"],
    "inference": ["arithmetic", "instruction"],
}

TASK_COMPAT = {
    "inference": ("nvidia/", "ai-router/", "local/lucidota-agent", "gemini/"),
    "reasoning": ("nvidia/", "ai-router/", "local/lucidota-agent", "gemini/"),
    "retrieval": ("nvidia/", "ai-router/", "local/lucidota-agent", "gemini/"),
    "debugging": ("nvidia/", "ai-router/", "local/lucidota-agent", "gemini/"),
    "instruction": ("nvidia/", "ai-router/", "local/lucidota-agent", "gemini/"),
    "code_execution": ("local/",),
}


class OperatorDispatch(Exception):
    def __init__(self, decision: RoutingDecision):
        self.decision = decision
        super().__init__(
            f"OPERATOR_DISPATCH: {decision.reason} "
            f"(strategy={decision.strategy})")


class CrossCheck(Exception):
    def __init__(self, decision: RoutingDecision, nvidia_execution: Execution):
        self.decision = decision
        self.nvidia_execution = nvidia_execution
        super().__init__(
            f"CROSS_CHECK: source result in execution "
            f"{nvidia_execution.execution_id}; operator to attempt "
            f"independently, then verify both.")


# ---------------------------------------------------------------- evidence

def _quality(model_id: str, task_class: str) -> dict | None:
    for tname in TASK_QUALITY_MAP.get(task_class, []):
        cell = _quality_cells().get(model_id, {}).get(tname)
        if cell:
            return cell
    return None


# P2 cache: capability.json parsed once per mtime (spree-A1: _quality_cells
# and _reliability re-parsed the file per model per task — ~10ms/call).
_capability_cache: dict = {}


def _capability_doc() -> dict:
    """Single cached parse of capability.json, keyed by mtime. Corrupt or
    missing file -> {} (callers treat as no evidence, never fabricate)."""
    if not CAPABILITY_JSON.exists():
        return {}
    try:
        mtime = CAPABILITY_JSON.stat().st_mtime
    except OSError:
        return {}
    cached = _capability_cache.get("capability")
    if cached and cached["mtime"] == mtime:
        return cached["doc"]
    try:
        doc = json.loads(CAPABILITY_JSON.read_text())
        if not isinstance(doc, dict):
            doc = {}
    except Exception:
        doc = {}
    _capability_cache["capability"] = {"mtime": mtime, "doc": doc}
    return doc


def _quality_cells() -> dict:
    """RT-A7: quality cells are validated on load. NaN/inf scores are
    rejected (logged as corrupt) instead of silently breaking the total order."""
    q = _capability_doc().get("quality", {})
    if not isinstance(q, dict):
        return {}
    clean = {}
    for model, tasks in q.items():
        clean[model] = {}
        for tname, cell in (tasks or {}).items():
            try:
                s = float(cell.get("score", float("nan")))
            except (TypeError, ValueError):
                continue
            if s != s or s in (float("inf"), float("-inf")):
                continue  # RT-A7: non-finite scores never enter ranking
            clean[model][tname] = cell
    return clean


def _nvidia_models_for(task: TaskFeatures, source) -> list[str]:
    models = []
    for name, cap in source.capabilities.items():
        if not name.startswith("input_capacity_tokens:"):
            continue
        model_id = name.split(":", 1)[1]
        if cap.measured and task.input_size <= cap.measured:
            models.append(model_id)
    # Deterministic order: measured quality desc, then model_id ASC.
    def sort_key(mid):
        cell = _quality(mid, task.task_class)
        return (cell["score"] if cell else -1.0, mid)
    ordered = sorted(set(models), key=lambda m: (-sort_key(m)[0], sort_key(m)[1]))
    return ordered


def _has_measured_capacity(source, input_size: int) -> bool:
    if input_size <= 0:
        return True
    for name, cap in source.capabilities.items():
        if "input_capacity" in name and cap.measured:
            try:
                if input_size <= int(cap.measured):
                    return True
            except (TypeError, ValueError):
                pass
    return False


def _task_value(task: TaskFeatures) -> float:
    """Proposer-supplied value, sanitized. RT-B1: default is 0.0 (unknown
    value never passes the trivia bar); clamped to [0,1]; non-numeric -> 0.0.
    UNKNOWN stays UNKNOWN — it does not become 0.5."""
    raw = (task.extra or {}).get("value", 0.0)
    try:
        v = float(raw)
    except (TypeError, ValueError):
        return 0.0
    if v != v:  # NaN
        return 0.0
    return max(0.0, min(1.0, v))


def _minted_priority(explicit: str | None, extra: dict,
                     policy: dict) -> str | None:
    """RT-B2: resolve an explicitly requested priority through the minting
    guard. Returns the honored priority, or None when no explicit priority
    was requested. The proposer cannot self-grant P0/P1: only
    governor-minted priority (priority_minted_by == "governor") may use
    them; anything else is demoted to P2. Canonical home of the rule —
    tests import this instead of duplicating it."""
    order = policy.get("priority_order") or ()
    if explicit in order:
        if explicit in ("P0", "P1") \
                and (extra or {}).get("priority_minted_by") != "governor":
            return "P2"
        return explicit
    return None


def _production_priority(task: TaskFeatures, policy: dict) -> str:
    extra = task.extra or {}
    minted = _minted_priority(extra.get("priority"), extra, policy)
    if minted is not None:
        return minted
    value = _task_value(task)
    for bar, pri in policy["priority_bands"]:
        if value >= bar:
            return pri
    return "P4"


def _valid_campaign(cid: str | None) -> bool:
    """RT-B4: campaigns are minted files, not truthy strings."""
    if not cid:
        return False
    return (CDIR / "campaigns" / f"{cid}.json").exists()


def _characterization_cells(task: TaskFeatures) -> list:
    cells = (task.extra or {}).get("characterizes") or []
    return [c for c in cells if isinstance(c, str) and c]


# RT-C13: conservative factor for unmeasured reliability. UNKNOWN is not
# perfect — an unmeasured source gets a capped contribution, flagged in
# the note, so it cannot outrank a measured-reliability source on
# reliability grounds alone.
UNKNOWN_RELIABILITY_FACTOR = 0.7


def _reliability(model_id: str) -> tuple[bool, float | None]:
    """Measured endpoint reliability. Separate from quality: a model can
    reason well and still flake 41% of the time (Ultra, pilot 2026-10-07).
    RT-C13: unknown reliability returns (False, None) — UNKNOWN, never
    scored as perfect."""
    r = _capability_doc().get("reliability", {})
    if not isinstance(r, dict):
        return False, None
    cell = r.get(model_id)
    if cell and isinstance(cell.get("successful_execution_rate"), (int, float)):
        return True, float(cell["successful_execution_rate"])
    return False, None


def _measured_quality_score(source_key: str, task: TaskFeatures, source) -> tuple[bool, float, str]:
    """(has_evidence, effective_quality, note). Effective quality discounts
    measured quality by measured reliability: 0.93 quality x 0.59 reliability
    = 0.55 expected. RT-C13: unmeasured reliability is UNKNOWN — capped at
    UNKNOWN_RELIABILITY_FACTOR and flagged, never assumed perfect."""
    if source.identity.provider_id == "nvidia":
        models = _nvidia_models_for(task, source)
        best, note = -1.0, ""
        for mid in models:
            cell = _quality(mid, task.task_class)
            if cell:
                rel_known, rel = _reliability(mid)
                if rel_known:
                    eff = cell["score"] * rel
                    rnote = f"{rel}"
                else:
                    eff = cell["score"] * UNKNOWN_RELIABILITY_FACTOR
                    rnote = "UNKNOWN"
                if eff > best:
                    best = eff
                    note = (f"{mid.split('/')[-1][:14]}: quality {cell['score']} "
                            f"x reliability {rnote}"
                            f" = {eff:.3f}")
        if best >= 0:
            return True, best, note
        return False, 0.0, "no quality data"
    # P2 (2026-10-08, Zack's explicit call): the LiteBox integration-quality
    # matrix feeds this same key — same epistemology as the NVIDIA cells.
    # effective = overall score x UNKNOWN reliability factor (no separate
    # reliability measurement exists yet). CONSEQUENCE, named explicitly:
    # key #3 sorts before the latency key, so measured evidence outranks
    # UNKNOWN — the generic-task default flips from subprocess to LiteBox.
    if source_key.startswith("local/litebox-"):
        return _litebox_integration_quality()
    if source_key.startswith("local/local-subprocess"):
        return _subprocess_quality()
    return False, 0.0, "no quality data"


# P2 cache: matrices are re-read only when the file changes.
_quality_cache: dict = {}


def _read_quality_matrix(glob_pattern: str, schema: str,
                         label: str) -> tuple[bool, float, str]:
    """Shared reader for quality matrices (P2 + symmetric subprocess).
    Returns (has_evidence, effective_quality, note). Any problem ->
    no evidence, never a fabricated number. effective = overall score x
    UNKNOWN_RELIABILITY_FACTOR, the same discount the NVIDIA path applies
    when reliability is unmeasured."""
    import glob
    files = sorted(glob.glob(glob_pattern))
    if not files:
        return False, 0.0, f"no {label} matrix"
    path = files[-1]
    try:
        mtime = Path(path).stat().st_mtime
    except OSError:
        return False, 0.0, f"{label} matrix unreadable"
    key = (label, path)
    cached = _quality_cache.get(key)
    if cached and cached["mtime"] == mtime:
        return cached["result"]
    try:
        m = json.loads(Path(path).read_text())
    except Exception as e:
        result = (False, 0.0, f"{label} matrix parse failed: {e}")
        _quality_cache[key] = {"mtime": mtime, "result": result}
        return result
    if m.get("schema") != schema:
        result = (False, 0.0, f"{label} matrix schema mismatch")
    elif not m.get("run_valid") or not m.get("canaries_pass"):
        result = (False, 0.0, f"{label} matrix run invalid or canaries failed")
    else:
        score = (m.get("overall") or {}).get("score")
        if not isinstance(score, (int, float)) or not 0 <= score <= 1:
            result = (False, 0.0, f"{label} matrix score missing/out of range")
        else:
            eff = score * UNKNOWN_RELIABILITY_FACTOR
            result = (True, eff,
                      f"{label} quality {score:.3f} x reliability "
                      f"UNKNOWN ({UNKNOWN_RELIABILITY_FACTOR}) = {eff:.3f} "
                      f"[{Path(path).name}]")
    _quality_cache[key] = {"mtime": mtime, "result": result}
    return result


_LITEBOX_QUALITY_GLOB = (
    "/home/hatch/workspace/goals/litebox-library-os-organelle-execution-substrate"
    "/files/integration-quality-live-*.json")

_SUBPROCESS_QUALITY_GLOB = (
    "/home/hatch/workspace/goals/litebox-library-os-organelle-execution-substrate"
    "/files/subprocess-quality-live-*.json")


def _litebox_integration_quality() -> tuple[bool, float, str]:
    return _read_quality_matrix(_LITEBOX_QUALITY_GLOB,
                                "integration-quality/1", "litebox")


def _subprocess_quality() -> tuple[bool, float, str]:
    # Symmetric measurement (wave-9 lane-2): subprocess is measured too,
    # so key #3 compares measured-vs-measured. Changes nothing for
    # generic tasks (0.453 < 0.626); makes router reasons honest.
    return _read_quality_matrix(_SUBPROCESS_QUALITY_GLOB,
                                "subprocess-quality/1", "subprocess")


# ---------------------------------------------------------------- ranking

def _rank_key(task: TaskFeatures, source_key: str, source,
              quota: dict, strategy: str, policy: dict) -> tuple:
    """Lexicographic sort key. LOWER sorts first (better).
    RT-A4: policy is a parameter, never the module global."""
    # 2. production priority
    pri = policy["priority_order"][_production_priority(task, policy)]
    # 3. verified productive value: evidence first, then reliability-discounted
    #    measured quality
    has_ev, qual, qnote = _measured_quality_score(source_key, task, source)
    # 4. waste avoidance: scarce + underutilized + non-trivial -> 0
    value = _task_value(task)
    scarce = source_key.startswith(policy["scarce_prefixes"])
    waste = 1
    if (scarce and value >= policy["value_bar"]
            and quota.get("utilization", 1.0) < policy["waste_utilization_threshold"]):
        waste = 0
    # 5. verification strength: can the candidate fulfill the strategy?
    strat_ok = 0
    if strategy in ("war_room", "cross_check") and not (
            source_key.startswith("nvidia/") or source_key.startswith("ai-router/")):
        strat_ok = 1
    # 6. completion time: policy latency classes
    latency = 9
    for prefix, cls in policy["latency_class"].items():
        if source_key.startswith(prefix):
            latency = cls
            break
    # 7. resource cost: free < scarce
    cost = 1 if scarce else 0
    return (pri, (0 if has_ev else 1), -qual, waste, strat_ok, latency, cost,
            source_key)


def _apply_compat(task, feasible_keys, infeasible):
    allowed = TASK_COMPAT.get(task.task_class)
    if not allowed:
        return feasible_keys
    kept = [k for k in feasible_keys if k.startswith(allowed)]
    for k in feasible_keys:
        if k not in kept:
            infeasible[k] = f"task-class incompatible: {task.task_class}"
    return kept


def choose_strategy(task: TaskFeatures, nvidia_feasible: bool = False,
                    cheap_feasible: bool = False,
                    policy: dict | None = None) -> str:
    """RT-C12: cascade exists now. high-stakes -> war_room; second opinion ->
    cross_check; valuable + NVIDIA feasible + cheap alternative -> cascade
    (cheap first, escalate on failure); else single."""
    policy = policy or POLICY
    high_stakes = task.security_class in ("high", "critical") or \
        task.failure_cost in ("high", "extreme")
    if task.extra.get("second_opinion") and nvidia_feasible:
        return "cross_check"
    if high_stakes and task.input_size > 50000:
        return "war_room"
    if (nvidia_feasible and cheap_feasible
            and _task_value(task) >= policy["value_bar"]):
        return "cascade"
    return "single"


def _quota_state(snapshot: dict | None = None) -> dict:
    # Snapshot injection: replay and tests pass resource state explicitly.
    # Operational calls read live. Never read wall-clock inside ranking.
    if snapshot is not None:
        return snapshot
    try:
        import budget as _b
        return _b.quota_state()
    except Exception:
        return {"utilization": 1.0, "remaining_estimate": 0}


def _canonical_hash(obj) -> str:
    """RT-A6: hash semantic content, not raw bytes. Formatting-only
    rewrites must not break replay equality.

    The canonical form is owned by integrity._canonical (ensure_ascii=False,
    UTF-8 raw — XIMPL-1/Rust parity, PL-C-04). This delegates to it so
    receipt hashes written here are byte-identical to what
    integrity.verify_receipt's content_hash computes at verification time.
    A local copy drifted once already (TM-6, 2026-10-09: ensure_ascii=True
    here vs False there broke honest-receipt replay on any non-ASCII
    trust-file content). Single source of truth — never re-inline.
    """
    return hashlib.sha256(
        integrity._canonical(obj).encode()).hexdigest()[:16]


def _registry_hash() -> str:
    try:
        return _canonical_hash(json.loads((CDIR / "registry.json").read_text()))
    except Exception:
        return "unreadable"


def _capability_hash() -> str:
    """RT-A1: capability.json is a decision input — it must be hashed."""
    try:
        return _canonical_hash(json.loads(CAPABILITY_JSON.read_text()))
    except Exception:
        return "unreadable"


def _route_impl(task: TaskFeatures, policy: dict, eval_time: str,
                quota: dict, exclude: tuple = ()) -> RoutingDecision:
    """The actual routing. quota is read ONCE by the caller (RT-A2).
    exclude: source keys to treat as infeasible (fallback)."""
    sources = reg.load()
    feasible_keys, infeasible = reg.feasible(task, sources)
    feasible_keys = _apply_compat(task, feasible_keys, infeasible)
    for k in exclude:
        if k in feasible_keys:
            feasible_keys.remove(k)
            infeasible[k] = "FALLBACK_EXCLUDED: failed on an earlier attempt"

    # RT-B3: characterizes_source is honored only with a non-empty
    # characterizes cell list. A bare flag is smuggling, not research.
    csrc = (task.extra or {}).get("characterizes_source")
    cells = _characterization_cells(task)
    csrc_note = ""
    if csrc and not cells:
        csrc_note = (f"characterizes_source={csrc} IGNORED: no characterizes "
                     "cell list (RT-B3)")
        csrc = None
    if csrc:
        kept = [k for k in feasible_keys if k.startswith(csrc)]
        for k in feasible_keys:
            if k not in kept:
                infeasible[k] = f"cannot characterize {csrc}"
        feasible_keys = kept

    # Budget gate (scarce sources only). Single quota read passed down.
    try:
        import budget as _b
        still = []
        for key in feasible_keys:
            ok, reason = _b.check(key, task, used=quota.get("used"))
            if ok:
                still.append(key)
            else:
                infeasible[key] = f"budget: {reason}"
        feasible_keys = still
    except ImportError:
        pass

    if not feasible_keys:
        return RoutingDecision(
            task_features=task, feasible_sources=[],
            infeasible=infeasible, chosen_source=None,
            strategy="single",
            reason="NO_FEASIBLE_SOURCE: " + "; ".join(
                f"{k} ({v})" for k, v in sorted(infeasible.items())))

    # Scarce-resource trivia gate (I8): quota is never consumed without a
    # legitimate workload. Below the value bar, scarce sources are
    # infeasible unless characterizing or on a VALID campaign (RT-B4).
    value = _task_value(task)
    campaign = (task.extra or {}).get("campaign")
    campaign_ok = _valid_campaign(campaign)
    campaign_note = ""
    if campaign and not campaign_ok:
        campaign_note = f"campaign={campaign} IGNORED: unrecognized (RT-B4)"
    if (value < policy["value_bar"]
            and not csrc
            and not campaign_ok):
        for key in list(feasible_keys):
            if key.startswith(policy["scarce_prefixes"]):
                feasible_keys.remove(key)
                infeasible[key] = (
                    "STRATEGIC_RESOURCE_RESERVED: task value "
                    f"{value} below bar {policy['value_bar']}")

    if not feasible_keys:
        return RoutingDecision(
            task_features=task, feasible_sources=[],
            infeasible=infeasible, chosen_source=None,
            strategy="single",
            reason="NO_FEASIBLE_SOURCE: " + "; ".join(
                f"{k} ({v})" for k, v in sorted(infeasible.items())))

    nvidia_ok = any(k.startswith("nvidia/") for k in feasible_keys)
    cheap_ok = any(not k.startswith(policy["scarce_prefixes"])
                   for k in feasible_keys)
    strategy = choose_strategy(task, nvidia_feasible=nvidia_ok,
                               cheap_feasible=cheap_ok, policy=policy)
    if strategy in ("war_room", "cross_check") and not any(
            k.startswith(("nvidia/", "ai-router/")) for k in feasible_keys):
        strategy = "single"

    ranked = sorted(
        ((_rank_key(task, k, sources[k], quota, strategy, policy), k)
         for k in feasible_keys),
        key=lambda r: r[0])
    best_rank, best_key = ranked[0]
    (pri, ev_rank, negq, waste, strat_ok, lat, cost, _) = best_rank
    has_ev = ev_rank == 0
    _, _, qnote = _measured_quality_score(best_key, task, sources[best_key])
    notes = " ".join(n for n in (csrc_note, campaign_note) if n)
    reason = (
        f"chose {best_key}: priority={_production_priority(task, policy)}, "
        f"effective_quality={'%.3f' % -negq if has_ev else 'UNKNOWN'}"
        f" ({qnote}), "
        f"waste_avoidance={'yes' if waste == 0 else 'no'}, "
        f"strategy={strategy}, policy={policy['version']}"
        + (f" [{notes}]" if notes else ""))
    return RoutingDecision(
        task_features=task,
        feasible_sources=sorted(feasible_keys),
        infeasible=dict(sorted(infeasible.items())),
        chosen_source=best_key,
        predicted_success=(-negq if has_ev else None),
        expected_utility=None,  # EU retired; lexicographic policy decides
        strategy=strategy,
        reason=reason)


def route(task: TaskFeatures, policy: dict | None = None,
          evaluation_time: str | None = None,
          resource_snapshot: dict | None = None) -> RoutingDecision:
    """Deterministic routing. evaluation_time is injected (ISO-8601);
    defaults to now for operational use, fixed for replay.
    Backward-compatible wrapper: reads quota once, then routes."""
    policy = policy or POLICY
    eval_time = evaluation_time or time.strftime("%Y-%m-%dT%H:%M:%SZ",
                                                 time.gmtime())
    quota = _quota_state(resource_snapshot)
    return _route_impl(task, policy, eval_time, quota)


# ---------------------------------------------------------------- decide

def _decision_hash(task: TaskFeatures, quota: dict, policy: dict,
                   evaluation_time: str,
                   chosen: str | None, strategy: str) -> str:
    """RT-A1: the hash covers EVERYTHING that affects the decision:
    task, registry content, capability content (quality/reliability),
    policy content (not just the version string), quota, time, outcome."""
    canonical = json.dumps({
        "task": {"task_class": task.task_class,
                 "input_size": task.input_size,
                 "security_class": task.security_class,
                 "failure_cost": task.failure_cost,
                 "extra": task.extra},
        "registry_hash": _registry_hash(),
        "capability_hash": _capability_hash(),
        "policy_hash": _canonical_hash(policy),
        "quota": {"utilization": quota.get("utilization"),
                  "remaining_estimate": quota.get("remaining_estimate"),
                  "used": quota.get("used")},
        "evaluation_time": evaluation_time,
        "chosen": chosen,
        "strategy": strategy,
    }, sort_keys=True)
    return hashlib.sha256(canonical.encode()).hexdigest()[:16]


def decide(task: TaskFeatures, policy: dict | None = None,
           evaluation_time: str | None = None,
           resource_snapshot: dict | None = None) -> dict:
    """
    Full decision receipt. RT-A2: quota is read ONCE here and passed down;
    the receipt certifies exactly the quota the decision was made under.
    Replay: same task, registry, capability, policy, snapshot, time
    -> same hash.
    """
    policy = policy or POLICY
    eval_time = evaluation_time or time.strftime("%Y-%m-%dT%H:%M:%SZ",
                                                 time.gmtime())
    quota = _quota_state(resource_snapshot)  # single read
    decision = _route_impl(task, policy, eval_time, quota)
    dh = _decision_hash(task, quota, policy, eval_time,
                        decision.chosen_source, decision.strategy)
    return {
        "decision_id": f"dec-{dh}",
        "policy_version": policy["version"],
        "evaluation_time": eval_time,
        "task_id": (task.extra or {}).get("task_id", ""),
        "candidate_sources": decision.feasible_sources,
        "rejected_candidates": decision.infeasible,
        "selected_plan": {"source": decision.chosen_source,
                          "strategy": decision.strategy},
        "quota_before": {"utilization": quota.get("utilization"),
                         "remaining_estimate": quota.get("remaining_estimate"),
                         "used": quota.get("used")},
        "quota_used": quota.get("used"),
        "decision_reason": decision.reason,
        "decision_hash": dh,
        "registry_hash": _registry_hash(),
        "capability_hash": _capability_hash(),
        "policy_hash": _canonical_hash(policy),
    }


# ---------------------------------------------------------------- execute

def _read_output_text(ex: Execution) -> str:
    """Read persisted raw output. Empty string if missing — never raises."""
    ref = ex.raw_output_ref or ""
    if ref:
        try:
            return Path(ref).read_text(encoding="utf-8", errors="replace")
        except OSError:
            return ""
    return ""


def _normalize_output(t: str) -> str:
    """Deterministic normalization for comparison: strip ends, rstrip lines."""
    return "\n".join(line.rstrip() for line in t.strip().splitlines())


def compare_outputs(a: str, b: str, max_diff_lines: int = 20) -> dict:
    """Deterministic comparator. Exact match on normalized text -> AGREE,
    else DISAGREE with a bounded diff summary."""
    na, nb = _normalize_output(a), _normalize_output(b)
    if na == nb:
        return {"verdict": "AGREE", "diff_summary": ""}
    la, lb = na.splitlines(), nb.splitlines()
    first = next((i for i, (x, y) in enumerate(zip(la, lb)) if x != y),
                 min(len(la), len(lb)))
    import difflib
    diff = list(difflib.unified_diff(la, lb, lineterm="", n=2))[:max_diff_lines]
    return {"verdict": "DISAGREE",
            "diff_summary":
                f"len_a={len(na)} len_b={len(nb)} "
                f"lines_a={len(la)} lines_b={len(lb)} "
                f"first_diff_line={first}\n" + "\n".join(diff)}


def _model_effective_quality(model_id: str, task: TaskFeatures) -> float:
    """Per-model reliability-discounted quality. Mirrors the inner loop of
    _measured_quality_score. -1.0 when no quality data."""
    cell = _quality(model_id, task.task_class)
    if not cell:
        return -1.0
    rel_known, rel = _reliability(model_id)
    return cell["score"] * (rel if rel_known else 1.0)


def _dispatch_nvidia_model(model: str, prompt: str, payload: dict,
                           task: TaskFeatures) -> Execution:
    """Dispatch to one specific NVIDIA model. RT-C5 normalization applied."""
    sys.path.insert(0, str(CDIR / "adapters"))
    import nvidia as ad
    try:
        ex = ad.execute(model, prompt,
                        max_tokens=payload.get("max_tokens", 2048),
                        purpose=payload.get("purpose", "router-dispatched"),
                        task_class=task.task_class)
    except Exception as e:
        from ledger import request_hash_for as _rhf
        ex = Execution(source_id="nvidia/nvidia-nim-hosted", status="error",
                       request_hash=_rhf(
                           f"router-fallback:nvidia/nvidia-nim-hosted:{model}",
                           prompt),
                       error=f"dispatch raised {type(e).__name__}: {e}")
    ex.task_features = task
    return ex


def _dispatch_gemini_model(model: str, prompt: str, payload: dict,
                           task: TaskFeatures) -> Execution:
    """Dispatch to one Gemini model. RT-C5 normalization applied."""
    sys.path.insert(0, str(CDIR / "adapters"))
    import gemini as ad
    try:
        ex = ad.execute(model, prompt,
                        max_tokens=payload.get("max_tokens", 512),
                        purpose=payload.get("purpose", "router-dispatched"),
                        task_class=task.task_class)
    except Exception as e:
        from ledger import request_hash_for as _rhf
        ex = Execution(source_id="gemini/gemini-direct", status="error",
                       request_hash=_rhf(
                           f"router-fallback:gemini/gemini-direct:{model}",
                           prompt),
                       error=f"dispatch raised {type(e).__name__}: {e}")
    ex.task_features = task
    return ex


def _dispatch(decision: RoutingDecision, task: TaskFeatures,
              prompt: str, payload: dict) -> Execution:
    provider = decision.chosen_source.split("/")[0]
    if provider == "nvidia":
        src = reg.load()[decision.chosen_source]
        models = _nvidia_models_for(task, src)
        model = models[0] if models else "openai/gpt-oss-20b"
        return _dispatch_nvidia_model(model, prompt, payload, task)
    if decision.chosen_source.startswith("local/local-subprocess"):
        sys.path.insert(0, str(CDIR / "adapters"))
        import subprocess_adapter as ad
        return ad.execute(payload.get("command", ""),
                          timeout=payload.get("timeout", 60))
    if decision.chosen_source.startswith("ai-router/"):
        sys.path.insert(0, str(CDIR / "adapters"))
        import ai_router as ad
        return ad.execute(prompt, model=payload.get("model", "openrouter/free"))
    if provider == "gemini":
        model = payload.get("model", "gemini-3.8-flash")
        return _dispatch_gemini_model(model, prompt, payload, task)
    raise RuntimeError(f"no executor wired for {decision.chosen_source}")


def execute(decision: RoutingDecision, payload: dict) -> Execution:
    """Single-dispatch primitive. No strategy handling: war_room and
    cross_check go through execute_strategy(). OperatorDispatch still
    raised for the operator path (caught by dispatch.py supervision)."""
    if not decision.chosen_source:
        raise RuntimeError("no feasible source: " + decision.reason)
    if decision.chosen_source.startswith("local/lucidota-agent"):
        raise OperatorDispatch(decision)
    task = decision.task_features
    prompt = payload.get("prompt", "")
    try:
        ex = _dispatch(decision, task, prompt, payload)
    except Exception as e:
        # RT-C5: adapter crashes become recorded failures, not silent death.
        from ledger import request_hash_for as _rhf
        ex = Execution(source_id=decision.chosen_source, status="error",
                       request_hash=_rhf(
                           f"router-fallback:{decision.chosen_source}", prompt),
                       error=f"dispatch raised {type(e).__name__}: {e}")
    ex.task_features = task
    return ex


def _panel_record(kind: str, ident: str, ex: Execution,
                  quality: float) -> dict:
    return {"kind": kind, "model": ident,
            "execution_id": ex.execution_id, "status": ex.status,
            "effective_quality": quality,
            "output_text": _read_output_text(ex) if ex.status == "success"
                           else ""}


def execute_war_room(decision: RoutingDecision, task: TaskFeatures,
                     prompt: str, payload: dict) -> dict:
    """RT-C6: a war room is two independent panels, not a label.
    Panel 1: best NVIDIA model by effective quality. Panel 2: second-best
    NVIDIA model, else ai-router as the second panel. Deterministic order,
    sequential dispatch (panel index order is the result order).
    Returns dict with panels, verdict, output_text, contested, executions,
    execution (primary)."""
    sources = reg.load()
    if decision.chosen_source not in sources:
        # PRIMARY-PATH GHOST in war_room: same defect class as the
        # cross_check primary (cf. IV-2026-10-08-UNREG-SRC-1, bf3cf64 on
        # the secondary path). A stale decision naming a source the
        # registry no longer knows must fail closed — never a bare index.
        from ledger import request_hash_for as _rhf
        ex = Execution(
            source_id=decision.chosen_source, status="error",
            request_hash=_rhf(f"router-fallback:{decision.chosen_source}",
                              prompt),
            error=f"primary source {decision.chosen_source} not in registry")
        ex.task_features = task
        panels = [_panel_record("nvidia", decision.chosen_source, ex, -1.0)]
        return {"strategy": "war_room", "panels": panels,
                "executions": [ex],
                "verdict": "ALL_FAILED", "diff_summary": "",
                "output_text": "", "contested": False,
                "execution": ex}
    src = sources[decision.chosen_source]
    models = _nvidia_models_for(task, src)  # quality desc, model_id ASC
    plan: list[tuple[str, str]] = []
    if models:
        plan.append(("nvidia", models[0]))
    if len(models) >= 2:
        plan.append(("nvidia", models[1]))
    else:
        _fs = decision.feasible_sources
        ai_feas = sorted(k for k in (_fs if isinstance(_fs, (list, tuple))
                                     else [])
                         if isinstance(k, str)
                         and k.startswith("ai-router/"))
        if ai_feas:
            plan.append(("ai-router", ai_feas[0]))

    panels, executions = [], []
    # SPREE-A1 (parallelization > correctness > speed): panels are
    # independent by construction (the whole point of a war room is two
    # independent attempts). Dispatch concurrently; results are collected
    # in plan order so `panels`, `executions`, and the verdict logic are
    # identical to the sequential version. Raw threads, not
    # ThreadPoolExecutor: CDIR's queue.py shadows stdlib `queue`, which
    # breaks concurrent.futures (see burn.py for the same trap).
    # Network I/O releases the GIL, so threads are the right primitive.
    import threading
    results: list = [None] * len(plan)

    def _run_panel(idx: int, item: tuple[str, str]) -> None:
        kind, ident = item
        try:
            if kind == "nvidia":
                q = _model_effective_quality(ident, task)
                ex = _dispatch_nvidia_model(ident, prompt, payload, task)
            else:
                q = -1.0  # ai-router: no measured quality; unknown stays unknown
                d2 = RoutingDecision(
                    task_features=task, feasible_sources=[ident],
                    infeasible={}, chosen_source=ident, strategy="single",
                    reason=f"war-room second panel: {ident}")
                ex = _dispatch(d2, task, prompt, payload)
                ex.task_features = task
        except Exception as e:
            from ledger import request_hash_for as _rhf
            ex = Execution(source_id=ident, status="error",
                           request_hash=_rhf(f"router-fallback:{ident}",
                                             prompt),
                           error=f"panel dispatch raised {type(e).__name__}: {e}")
            ex.task_features = task
            q = -1.0
        results[idx] = (_panel_record(kind, ident, ex, q), ex)

    threads = [threading.Thread(target=_run_panel, args=(i, item),
                                name=f"warroom-{i}", daemon=True)
               for i, item in enumerate(plan)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    for panel_rec, ex in results:
        panels.append(panel_rec)
        executions.append(ex)

    ok = [p for p in panels if p["status"] == "success"]
    if not ok:
        verdict, output_text, contested = "ALL_FAILED", "", False
    elif len(ok) == 1:
        verdict, output_text, contested = "SOLO", ok[0]["output_text"], False
    else:
        cmp = compare_outputs(ok[0]["output_text"], ok[1]["output_text"])
        if cmp["verdict"] == "AGREE":
            verdict, output_text, contested = "AGREE", ok[0]["output_text"], False
        else:
            # Disagreement: higher effective quality wins, flagged contested.
            best = max(ok, key=lambda p: (p["effective_quality"], p["model"]))
            verdict = "DISAGREE"
            output_text = best["output_text"]
            contested = True
    primary = next((e for e, p in zip(executions, panels)
                    if p["status"] == "success"), executions[0])
    return {"strategy": "war_room", "panels": panels, "executions": executions,
            "verdict": verdict,
            "diff_summary": cmp["diff_summary"] if len(ok) > 1
                            and verdict == "DISAGREE" else "",
            "output_text": output_text, "contested": contested,
            "execution": primary}


def execute_cross_check(decision: RoutingDecision, task: TaskFeatures,
                        prompt: str, payload: dict,
                        quota: dict, policy: dict) -> dict:
    """RT-C8: cross_check performs the independent attempt for real.
    Primary: best NVIDIA model. Secondary: the source the governor would
    pick with NVIDIA excluded (deterministic policy order), excluding the
    operator path (it cannot self-execute here). Outputs compared with the
    deterministic comparator; both executions returned with a verdict."""
    sources = reg.load()
    if decision.chosen_source not in sources:
        # PRIMARY-PATH GHOST (the ~L778 bare index): a stale decision
        # naming a source the registry no longer knows — the same defect
        # class as IV-2026-10-08-UNREG-SRC-1, which bf3cf64 fixed on the
        # secondary path. Mirror the fail-closed pattern: record the
        # unknown primary honestly and return a clean verdict, never a
        # bare KeyError. Redteam-5 confirmed this exploitable (D8).
        from ledger import request_hash_for as _rhf
        primary_ex = Execution(
            source_id=decision.chosen_source, status="error",
            request_hash=_rhf(f"router-fallback:{decision.chosen_source}",
                              prompt),
            error=f"primary source {decision.chosen_source} not in registry")
        primary_ex.task_features = task
        return {"strategy": "cross_check",
                "primary": {"execution_id": primary_ex.execution_id,
                            "status": primary_ex.status},
                "secondary": None,
                "executions": [primary_ex],
                "unregistered_candidates": [decision.chosen_source],
                "verdict": "PRIMARY_FAILED", "diff_summary": "",
                "output_text": "",
                "contested": False,
                "execution": primary_ex}
    src = sources[decision.chosen_source]
    models = _nvidia_models_for(task, src)

    # SPREE-A1 (parallelization): the secondary candidate selection does
    # not depend on the primary outcome — only the verdict gating does.
    # Hoist selection, dispatch both concurrently, gate afterwards.
    # RT5-2026-10-08-XCHECK-MALFORMED: feasible_sources may be None or
    # carry non-string entries. Fail closed: coerce, keep strings only.
    # FSX-102 residual: a non-iterable scalar (e.g. 42) or a bare string
    # also escaped — only a real list/tuple of entries is iterable input;
    # anything else coerces to no candidates.
    _fs = decision.feasible_sources
    feasible = list(_fs) if isinstance(_fs, (list, tuple)) else []
    cands = [k for k in feasible
             if isinstance(k, str)
             and not k.startswith("nvidia/")
             and not k.startswith("local/lucidota-agent")]
    unregistered_candidates = [k for k in cands if k not in sources]
    known = [k for k in cands if k in sources]
    second_key = (sorted(
        known,
        key=lambda k: _rank_key(task, k, sources[k], quota,
                               "single", policy))[0]
                  if known else None)

    from threading import Thread as _Thread

    def _run_primary() -> None:
        ex = _dispatch_nvidia_model(
            models[0] if models else "openai/gpt-oss-20b",
            prompt, payload, task)
        ex.task_features = task
        box["primary"] = ex

    def _run_secondary() -> None:
        # IV-2026-10-08-UNREG-SRC-1: fail closed on dispatch errors.
        try:
            d2 = RoutingDecision(
                task_features=task, feasible_sources=[second_key],
                infeasible={}, chosen_source=second_key,
                strategy="single",
                reason=f"cross-check independent attempt: {second_key}")
            ex = _dispatch(d2, task, prompt, payload)
            ex.task_features = task
        except Exception as e:
            from ledger import request_hash_for as _rhf
            ex = Execution(
                source_id=second_key, status="error",
                request_hash=_rhf(f"router-fallback:{second_key}", prompt),
                error=f"cross-check dispatch raised {type(e).__name__}: {e}")
            ex.task_features = task
        box["secondary"] = ex

    # Raw threads (not ThreadPoolExecutor): CDIR's queue.py shadows
    # stdlib `queue`. Results via shared box; join before use.
    box: dict = {}
    threads = [_Thread(target=_run_primary, name="xcheck-primary",
                       daemon=True)]
    if second_key:
        threads.append(_Thread(target=_run_secondary,
                               name="xcheck-secondary", daemon=True))
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    primary_ex = box["primary"]
    secondary_ex = box.get("secondary")

    executions = [primary_ex]
    secondary_rec = None

    if primary_ex.status == "success":
        if not cands:
            verdict, diff = "NO_SECONDARY", ""
        elif not known:
            verdict, diff = "SECONDARY_UNAVAILABLE", ""
        else:
            executions.append(secondary_ex)
            secondary_rec = {"source": second_key,
                             "execution_id": secondary_ex.execution_id,
                             "status": secondary_ex.status}
            if secondary_ex.status == "success":
                cmp = compare_outputs(_read_output_text(primary_ex),
                                      _read_output_text(secondary_ex))
                verdict = cmp["verdict"]
                diff = cmp["diff_summary"]
            else:
                verdict, diff = "SECONDARY_FAILED", ""
    else:
        verdict, diff = "PRIMARY_FAILED", ""

    return {"strategy": "cross_check",
            "primary": {"execution_id": primary_ex.execution_id,
                        "status": primary_ex.status},
            "secondary": secondary_rec,
            "executions": executions,
            "unregistered_candidates": unregistered_candidates,
            "verdict": verdict, "diff_summary": diff,
            "output_text": _read_output_text(primary_ex)
                           if primary_ex.status == "success" else "",
            "contested": verdict == "DISAGREE",
            "execution": primary_ex}


def execute_strategy(decision: RoutingDecision, payload: dict,
                     quota: dict | None = None,
                     policy: dict | None = None) -> dict:
    """Unified strategy entry point. Always returns a dict with 'execution'
    (the primary Execution), 'executions' (all of them), 'strategy',
    'verdict', 'output_text', 'contested'. Recording is the caller's job.
    OperatorDispatch still raised for the operator path."""
    if not decision.chosen_source:
        raise RuntimeError("no feasible source: " + decision.reason)
    if decision.chosen_source.startswith("local/lucidota-agent"):
        raise OperatorDispatch(decision)
    task = decision.task_features
    prompt = payload.get("prompt", "")
    if decision.strategy == "war_room":
        import warroom as _w
        prompt = _w.pack(payload.get("warroom_bundle", {"mission": prompt}))
        return execute_war_room(decision, task, prompt, payload)
    if decision.strategy == "cross_check":
        return execute_cross_check(decision, task, prompt, payload,
                                   quota or _quota_state(), policy or POLICY)
    ex = execute(decision, payload)
    return {"strategy": "single", "execution": ex, "executions": [ex],
            "verdict": "SINGLE", "diff_summary": "",
            "output_text": _read_output_text(ex) if ex.status == "success"
                           else "",
            "contested": False}


# CrossCheck: retained for backward compatibility; no longer raised.
# cross_check is now performed inline by execute_strategy() (RT-C8).


def execute_with_fallback(task: TaskFeatures, payload: dict,
                          policy: dict | None = None,
                          evaluation_time: str | None = None,
                          max_fallbacks: int = 2) -> dict:
    """
    RT-C4: the spec's fallback chain, deterministic and bounded.
    On failure: re-route excluding the failed source, up to max_fallbacks.
    Fallback never lowers the evidence requirement — it changes the source.
    Returns {"execution": ..., "attempts": [...], "strategy_result": ...};
    every execution (including war-room panels and cross-check secondaries)
    is ledger-recorded. Raises OperatorDispatch through (worker-handled).
    """
    from ledger import record as ledger_record
    import budget as _b
    policy = policy or POLICY
    eval_time = evaluation_time or time.strftime("%Y-%m-%dT%H:%M:%SZ",
                                                 time.gmtime())
    # RT-C9: hold the budget lock across the whole route->execute window.
    lock = _b.budget_lock()
    try:
        return _execute_with_fallback_locked(
            task, payload, policy, eval_time, max_fallbacks)
    finally:
        lock.close()


def _execute_with_fallback_locked(task: TaskFeatures, payload: dict,
                                  policy: dict, eval_time: str,
                                  max_fallbacks: int) -> dict:
    from ledger import record as ledger_record
    quota = _quota_state()  # single read, under lock
    attempts = []
    excluded: list[str] = []
    for n in range(max_fallbacks + 1):
        decision = _route_impl(task, policy, eval_time, quota,
                               exclude=tuple(excluded))
        if not decision.chosen_source:
            break
        if decision.strategy == "cascade" and n == 0:
            # Cascade: cheapest feasible first, escalate to scarce on failure.
            sources = reg.load()
            cheap_first = sorted(
                decision.feasible_sources,
                key=lambda k: (
                    0 if not k.startswith(policy["scarce_prefixes"]) else 1,
                    _rank_key(task, k, sources[k], quota,
                              decision.strategy, policy)))
            if cheap_first[0] != decision.chosen_source:
                decision = RoutingDecision(
                    task_features=decision.task_features,
                    feasible_sources=decision.feasible_sources,
                    infeasible=decision.infeasible,
                    chosen_source=cheap_first[0],
                    predicted_success=decision.predicted_success,
                    expected_utility=decision.expected_utility,
                    strategy=decision.strategy,
                    reason=decision.reason + " [cascade: cheapest first]")
        decision = RoutingDecision(
            task_features=decision.task_features,
            feasible_sources=decision.feasible_sources,
            infeasible=decision.infeasible,
            chosen_source=decision.chosen_source,
            predicted_success=decision.predicted_success,
            expected_utility=decision.expected_utility,
            strategy=decision.strategy,
            reason=decision.reason + (f" [fallback attempt {n}, "
                    f"excluded={excluded}]" if n else ""))
        try:
            res = execute_strategy(decision, payload,
                                   quota=quota, policy=policy)
        except OperatorDispatch:
            raise
        for ex in res["executions"]:
            ledger_record(ex)
            attempts.append({"attempt": n, "source": ex.source_id,
                             "strategy": res["strategy"],
                             "verdict": res["verdict"],
                             "status": ex.status,
                             "execution_id": ex.execution_id})
        if res["execution"].status == "success":
            return {"execution": res["execution"], "attempts": attempts,
                    "fallbacks_used": n, "strategy_result": res}
        excluded.append(decision.chosen_source)
    raise RuntimeError(
        f"ALL_SOURCES_FAILED after {len(attempts)} attempts: "
        f"{[(a['source'], a['status']) for a in attempts]}")


def verify_execution(execution: Execution, method: str,
                     details: dict | None = None) -> Verification:
    strength = {"compiler": 5, "unit_test": 5, "integration_test": 5,
                "exact": 4, "schema": 4, "independent_source": 3,
                "independent_model": 2, "human": 1, "none": 0}.get(method, 0)
    verified = execution.status == "success" and (details or {}).get("passed", False)
    return Verification(execution_id=execution.execution_id, method=method,
                        strength=strength, verified=verified,
                        details=details or {})


def observe(decision: RoutingDecision, execution: Execution,
            verification: Verification, verified_value: float | None = None) -> dict:
    from ledger import record as ledger_record
    ledger_record(execution)
    obs = RoutingObservation(
        task_features=decision.task_features,
        candidate_sources=decision.feasible_sources,
        chosen_source=decision.chosen_source or "none",
        predicted_success=decision.predicted_success,
        actual_success=1.0 if verification.verified else 0.0,
        verified_value=verified_value,
        cost=execution.cost, latency_ms=execution.latency_ms,
        outcome="success" if verification.verified else
                ("unknown" if verification.strength == 0 else "failure"))
    obs_rec = {
        "observation_id": obs.observation_id,
        "task_features": (decision.task_features.__dict__ if decision.task_features else {}),
        "chosen_source": obs.chosen_source,
        "predicted_success": obs.predicted_success,
        "actual_success": obs.actual_success,
        "verified_value": obs.verified_value,
        "outcome": obs.outcome,
        "created_at": obs.created_at,
    }
    with open(CDIR / "routing-observations.jsonl", "a") as f:
        f.write(json.dumps(obs_rec) + "\n")
    return obs_rec


if __name__ == "__main__":
    t = TaskFeatures(task_class="inference", input_size=5000,
                     extra={"value": 0.6, "purpose": "smoke"})
    r = decide(t, evaluation_time="2026-10-07T18:00:00Z")
    print("chosen:", r["selected_plan"])
    print("reason:", r["decision_reason"])
    print("hash:", r["decision_hash"])
    r2 = decide(t, evaluation_time="2026-10-07T18:00:00Z")
    print("replay identical:", r2["decision_hash"] == r["decision_hash"])
