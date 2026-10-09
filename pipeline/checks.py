"""PIPE-007 — deterministic check ops (per-tier completion).

Minimal-architecture check layer: Compare / Calculate / Compare-against-policy /
Route / Track / Stop. These are DETERMINISTIC information operations, not
semantic judgment. No generative model is consulted by any op.

A check never declares acceptance: outcome is pass | fail | unknown.
Unmeasurable -> unknown (INV-02), never inferred-pass. Court verdicts remain
the acceptance authority; these ops gate tier boundaries only:
  T3 results feed T2 only through check_t3_completion pass;
  T2 results feed T1 only through check_t2_consistency pass.

Op vocabulary (closed, exact-case) per BATCH-1 TASK 4 brief:
  compare, compare-policy, calculate, route, track, stop,
  t3-completion, t2-consistency, t1-coherence
NOTE (schema delta, recorded in lane report): lucidota-sched/1#check-result
(SPEC 03-schemas.md §20) pins op to {Compare, Calculate, Compare-against-policy}
and outcome to {pass, fail}. This module codes to the brief: the extra ops
(route/track/stop, tier-scoped composites) and the `unknown` outcome are
required by PIPE-007 acceptance (INV-02 unmeasurable->unknown; forged evidence
-> fail/unknown never pass). The schema needs the corresponding extension.

Write scope: this module only. Existing anchors (queue.py, dispatch.py,
envelope.py, ledger.py, governor.py, court.py) are KEEP — read or called,
never rewritten. compare_against_policy and route_track_stop take injectable
stubs at lane time; real governor/court/queue wiring is a later integration
point. The lane-time defaults are fail-closed by construction: the default
policy stub NEVER returns pass.
"""

from __future__ import annotations

import hashlib
import json
import math
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional

# ---------------------------------------------------------------------------
# Closed vocabularies + i64 guard (SPEC §0.2)
# ---------------------------------------------------------------------------

OPS = (
    "compare",
    "compare-policy",
    "calculate",
    "route",
    "track",
    "stop",
    "t3-completion",
    "t2-consistency",
    "t1-coherence",
)

TIERS = (1, 2, 3)

I64_MIN = -(2**63)
I64_MAX = 2**63 - 1


def assert_i64(name: str, value: Any) -> int:
    """Pin an integer to the i64 contract. Schema violations raise."""
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name}: expected i64 int, got {type(value).__name__}")
    if not (I64_MIN <= value <= I64_MAX):
        raise ValueError(f"{name}: {value} outside i64 range")
    return value


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def canonical_bytes(obj: Any) -> bytes:
    """Canonical JSON encoding used for every content hash this module makes."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=True).encode("utf-8")


def content_hash(content: Any) -> str:
    if isinstance(content, bytes):
        return sha256_hex(content)
    if isinstance(content, str):
        return sha256_hex(content.encode("utf-8"))
    return sha256_hex(canonical_bytes(content))


# ---------------------------------------------------------------------------
# CheckResult
# ---------------------------------------------------------------------------

_CHECKRESULT_FIELDS = ("task_id", "tier", "op", "pass", "evidence_refs", "measured")


@dataclass(frozen=True)
class CheckResult:
    """One deterministic check outcome.

    `passed` is tri-state: True (pass), False (fail), None (unknown).
    Field serializes as "pass" (brief field name); `pass` is a Python
    keyword so the attribute is `passed`.
    """

    task_id: str
    tier: int
    op: str
    passed: Optional[bool]
    evidence_refs: List[str] = field(default_factory=list)
    measured: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not isinstance(self.task_id, str) or not self.task_id:
            raise ValueError("task_id: non-empty string required")
        assert_i64("tier", self.tier)
        if self.tier not in TIERS:
            raise ValueError(f"tier: {self.tier} not in {TIERS} (no fourth tier)")
        if self.op not in OPS:
            raise ValueError(f"op: {self.op!r} not in closed vocabulary {OPS}")
        # Strict tri-state: `1 == True` in Python, so `in (True, False, None)`
        # would admit ints. Identity checks keep the contract exact.
        if not (self.passed is True or self.passed is False
                or self.passed is None):
            raise ValueError("passed: must be True, False, or None (unknown)")
        if not isinstance(self.evidence_refs, list):
            raise ValueError("evidence_refs: list required")
        for ref in self.evidence_refs:
            # Bare booleans are never evidence (forgery pattern, §20).
            if isinstance(ref, bool) or not isinstance(ref, str) or not ref:
                raise ValueError(
                    "evidence_refs: entries must be non-empty strings "
                    "(seals/hashes); bare booleans rejected"
                )
        if self.passed is True and not self.evidence_refs:
            raise ValueError("passed=True requires >= 1 evidence ref")
        if not isinstance(self.measured, dict):
            raise ValueError("measured: dict required")
        for key, value in self.measured.items():
            if isinstance(value, int) and not isinstance(value, bool):
                assert_i64(f"measured[{key!r}]", value)
            elif isinstance(value, float) and not math.isfinite(value):
                # inf/nan serialize as Infinity/NaN: invalid JSON, which
                # would corrupt the append-only JSONL receipt contract.
                raise ValueError(
                    f"measured[{key!r}]: non-finite float would emit invalid JSON"
                )

    def to_dict(self) -> Dict[str, Any]:
        return {
            "task_id": self.task_id,
            "tier": self.tier,
            "op": self.op,
            "pass": self.passed,
            "evidence_refs": list(self.evidence_refs),
            "measured": dict(self.measured),
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "CheckResult":
        if not isinstance(data, dict):
            raise ValueError("CheckResult.from_dict: dict required")
        unknown = set(data) - set(_CHECKRESULT_FIELDS)
        if unknown:
            raise ValueError(f"CheckResult: unknown fields rejected: {sorted(unknown)}")
        missing = [f for f in ("task_id", "tier", "op", "pass") if f not in data]
        if missing:
            raise ValueError(f"CheckResult: missing required fields: {missing}")
        return cls(
            task_id=data["task_id"],
            tier=data["tier"],
            op=data["op"],
            passed=data["pass"],
            evidence_refs=data.get("evidence_refs", []),
            measured=data.get("measured", {}),
        )


def _combine(outcomes: List[Optional[bool]]) -> Optional[bool]:
    """Precedence: fail > unknown > pass."""
    if any(o is False for o in outcomes):
        return False
    if any(o is None for o in outcomes):
        return None
    return True


# ---------------------------------------------------------------------------
# compare_calculate — acceptance comparisons over one artifact (pure)
# ---------------------------------------------------------------------------

_CMP_OPS = ("eq", "le", "ge")


def _apply_cmp(cmp: str, actual: Any, expected: Any) -> Optional[bool]:
    if cmp not in _CMP_OPS:
        raise ValueError(f"check cmp: {cmp!r} not in {_CMP_OPS}")
    if actual is None:
        return None  # unmeasurable
    try:
        if cmp == "eq":
            return bool(canonical_bytes(actual) == canonical_bytes(expected))
        if cmp == "le":
            return bool(actual <= expected)
        return bool(actual >= expected)
    except TypeError:
        return None  # incomparable -> unmeasurable, never inferred


def _compare_artifact(artifact: Dict[str, Any],
                      acceptance: Dict[str, Any]) -> "tuple[Optional[bool], List[str], Dict[str, Any]]":
    """Shared deterministic core: returns (outcome, evidence_refs, measured)."""
    if not isinstance(artifact, dict) or not isinstance(acceptance, dict):
        raise ValueError("artifact and acceptance must be dicts")

    content = artifact.get("content")
    if content is None:
        return None, [], {"reason": "artifact content unmeasurable"}

    digest = content_hash(content)
    evidence = [digest]
    measured: Dict[str, Any] = {"content_sha256": digest}
    outcomes: List[Optional[bool]] = []

    expected_sha = acceptance.get("expected_sha256")
    if expected_sha is not None:
        if not isinstance(expected_sha, str):
            raise ValueError("acceptance.expected_sha256: hex string required")
        outcomes.append(digest == expected_sha.lower())
        measured["sha256_match"] = digest == expected_sha.lower()

    for check in acceptance.get("checks", []):
        if not isinstance(check, dict):
            raise ValueError("acceptance.checks entries must be dicts")
        f, cmp, exp = check.get("field"), check.get("cmp", "eq"), check.get("value")
        if not f:
            raise ValueError("acceptance.checks entry missing 'field'")
        actual = artifact.get("measured", {}).get(f)
        outcomes.append(_apply_cmp(cmp, actual, exp))
        measured[f"check:{f}"] = actual

    for want in acceptance.get("expected_results", []):
        if not isinstance(want, dict):
            raise ValueError("acceptance.expected_results entries must be dicts")
        got = None
        for rec in artifact.get("command_results", []):
            if isinstance(rec, dict) and rec.get("command") == want.get("command"):
                got = rec
                break
        if got is None:
            outcomes.append(False)
            continue
        match = (
            got.get("exit_code") == want.get("exit_code")
            and str(got.get("stdout_sha256", "")).lower()
            == str(want.get("stdout_sha256", "")).lower()
        )
        outcomes.append(match)
        evidence.append(content_hash(got))

    return _combine(outcomes) if outcomes else True, evidence, measured


def compare_calculate(artifact: Dict[str, Any],
                      acceptance: Dict[str, Any],
                      tier: int = 3) -> CheckResult:
    """Run the work order's acceptance comparisons; hash artifacts. Pure."""
    assert_i64("tier", tier)
    if tier not in TIERS:
        raise ValueError(f"tier: {tier} not in {TIERS}")
    task_id = artifact.get("task_id", "") if isinstance(artifact, dict) else ""
    outcome, evidence, measured = _compare_artifact(artifact, acceptance)
    return CheckResult(task_id=task_id, tier=tier, op="compare",
                       passed=outcome, evidence_refs=evidence, measured=measured)


# ---------------------------------------------------------------------------
# check_t3_completion — one numbered goal => one verdict
# ---------------------------------------------------------------------------

def check_t3_completion(unit: Dict[str, Any],
                        artifact: Dict[str, Any]) -> CheckResult:
    """Tier-3 gate: the unit's completion condition, executed deterministically."""
    if not isinstance(unit, dict) or not isinstance(artifact, dict):
        raise ValueError("unit and artifact must be dicts")
    task_id = unit.get("task_id", "")
    unit_tier = unit.get("tier", 3)
    assert_i64("unit.tier", unit_tier)
    if unit_tier != 3:
        raise ValueError("check_t3_completion: unit.tier must be 3")

    evidence: List[str] = []
    measured: Dict[str, Any] = {}
    outcomes: List[Optional[bool]] = []

    # Binding: artifact must belong to this unit (Compare, not trust).
    bound = (artifact.get("task_id") == unit.get("task_id")
             and artifact.get("item_id") == unit.get("item_id"))
    outcomes.append(bound)
    measured["bound"] = bound
    if not bound:
        return CheckResult(task_id=task_id, tier=3, op="t3-completion",
                           passed=False, evidence_refs=evidence, measured=measured)

    cond = unit.get("completion_condition", {})
    if not isinstance(cond, dict):
        raise ValueError("unit.completion_condition: dict required")
    for req_field in cond.get("required_fields", []):
        present = req_field in artifact
        outcomes.append(present)
        measured[f"field:{req_field}"] = present

    content = artifact.get("content")
    if content is None:
        outcomes.append(None)
    else:
        digest = content_hash(content)
        evidence.append(digest)
        measured["content_sha256"] = digest
        expected_sha = cond.get("expected_sha256")
        if expected_sha is not None:
            match = digest == str(expected_sha).lower()
            outcomes.append(match)
            measured["sha256_match"] = match

    return CheckResult(task_id=task_id, tier=3, op="t3-completion",
                       passed=_combine(outcomes), evidence_refs=evidence,
                       measured=measured)


# ---------------------------------------------------------------------------
# check_t2_consistency — bounded in-group inconsistency check
# ---------------------------------------------------------------------------

def check_t2_consistency(bundle: Dict[str, Any],
                         artifacts: List[Dict[str, Any]]) -> CheckResult:
    """Tier-2 gate: deterministic cross-item comparisons declared in the bundle.

    Inconsistencies beyond the declared bound -> fail. They are never
    "resolved" by judgment here; repair is a new attempt via fixed retry rules.
    """
    if not isinstance(bundle, dict) or not isinstance(artifacts, list):
        raise ValueError("bundle must be dict, artifacts must be list")
    task_id = bundle.get("task_id", "")
    item_ids = bundle.get("item_ids", [])
    if not isinstance(item_ids, list):
        raise ValueError("bundle.item_ids: list required")

    evidence: List[str] = []
    measured: Dict[str, Any] = {}
    outcomes: List[Optional[bool]] = []

    # Every member item consumed (tier=2 completion condition).
    seen = {a.get("item_id") for a in artifacts
            if isinstance(a, dict) and a.get("item_id") is not None}
    missing = [i for i in item_ids if i not in seen]
    outcomes.append(not missing)
    measured["missing_items"] = missing
    for a in artifacts:
        if isinstance(a, dict) and a.get("content") is not None:
            evidence.append(content_hash(a["content"]))

    for comp in bundle.get("comparisons", []):
        if not isinstance(comp, dict):
            raise ValueError("bundle.comparisons entries must be dicts")
        key, kind = comp.get("key"), comp.get("kind", "agree")
        if not key:
            raise ValueError("bundle.comparisons entry missing 'key'")
        values = [a.get("measured", {}).get(key) for a in artifacts
                  if isinstance(a, dict)]
        present = [v for v in values if v is not None]
        if len(present) < len(artifacts):
            outcomes.append(None)  # unmeasurable somewhere -> unknown
            measured[f"comparison:{key}"] = "unmeasurable"
            continue
        if kind == "agree":
            outcomes.append(
                all(canonical_bytes(v) == canonical_bytes(present[0])
                    for v in present))
            measured[f"comparison:{key}"] = "agree" if outcomes[-1] else "disagree"
        elif kind == "within":
            bound = comp.get("bound")
            if bound is None:
                outcomes.append(None)
                measured[f"comparison:{key}"] = "bound unmeasurable"
                continue
            assert_i64("comparison.bound", bound)
            if any(isinstance(v, bool) or not isinstance(v, int) for v in present):
                outcomes.append(None)  # non-numeric -> unmeasurable
                measured[f"comparison:{key}"] = "non-numeric"
                continue
            spread = max(present) - min(present)
            outcomes.append(spread <= bound)
            measured[f"comparison:{key}:spread"] = spread
        else:
            raise ValueError(f"comparison kind: {kind!r} not in ('agree','within')")

    return CheckResult(task_id=task_id, tier=2, op="t2-consistency",
                       passed=_combine(outcomes), evidence_refs=evidence,
                       measured=measured)


# ---------------------------------------------------------------------------
# check_t1_coherence — work-order acceptance over the integrated artifact
# ---------------------------------------------------------------------------

def check_t1_coherence(kit: Dict[str, Any],
                       integrated_artifact: Dict[str, Any]) -> CheckResult:
    """Tier-1 gate: T1 owns coherence; this check verifies it deterministically.

    Requires: every referenced Tier-2 check passed, every checklist item has
    bound evidence, and the work-order acceptance comparisons hold over the
    integrated artifact.
    """
    if not isinstance(kit, dict) or not isinstance(integrated_artifact, dict):
        raise ValueError("kit and integrated_artifact must be dicts")
    task_id = kit.get("task_id", "")

    evidence: List[str] = []
    measured: Dict[str, Any] = {}
    outcomes: List[Optional[bool]] = []

    # All Tier-2 results feeding T1 must be pass (tier boundary gate).
    t2_bad = [r.get("check_id") for r in kit.get("tier2_refs", [])
              if isinstance(r, dict) and r.get("outcome") != "pass"]
    outcomes.append(not t2_bad)
    measured["t2_nonpass_refs"] = t2_bad

    # Checklist exhausted: every item has bound evidence.
    ev_per_item = kit.get("evidence_per_item", {})
    if not isinstance(ev_per_item, dict):
        raise ValueError("kit.evidence_per_item: dict required")
    uncovered = [i for i in kit.get("checklist", [])
                 if not ev_per_item.get(i)]
    outcomes.append(not uncovered)
    measured["uncovered_items"] = uncovered
    for refs in ev_per_item.values():
        if isinstance(refs, list):
            evidence.extend(r for r in refs
                            if isinstance(r, str) and r and not isinstance(r, bool))

    # Work-order acceptance over the integrated artifact.
    acc_outcome, acc_evidence, acc_measured = _compare_artifact(
        integrated_artifact, kit.get("acceptance", {}))
    outcomes.append(acc_outcome)
    evidence.extend(acc_evidence)
    measured["acceptance"] = acc_measured

    return CheckResult(task_id=task_id, tier=1, op="t1-coherence",
                       passed=_combine(outcomes), evidence_refs=evidence,
                       measured=measured)


# ---------------------------------------------------------------------------
# compare_against_policy — policy oracle, not judge (injectable stub)
# ---------------------------------------------------------------------------

PolicyOracle = Callable[[Dict[str, Any], Dict[str, Any]], Dict[str, Any]]


def _default_policy_stub(task: Dict[str, Any],
                         decision: Dict[str, Any]) -> Dict[str, Any]:
    """Lane-time default: fail-closed. NEVER returns pass.

    - Forged bare-True / bare-boolean evidence -> fail (never pass).
    - Malformed (non-string) evidence refs -> fail.
    - Missing policy_ref or empty evidence -> unknown (unmeasurable).
    - Everything else -> unknown: without an injected oracle (governor.govern /
      court.derive_status) this stub cannot authorize, so it must not pass.
    """
    refs = decision.get("evidence_refs", [])
    bare = decision.get("evidence")

    if isinstance(bare, bool):
        return {"verdict": False,
                "evidence_refs": [],
                "measured": {"reason": "forged bare-boolean evidence"}}
    if isinstance(refs, list):
        for r in refs:
            if isinstance(r, bool):
                return {"verdict": False,
                        "evidence_refs": [],
                        "measured": {"reason": "bare-boolean in evidence_refs"}}
        if refs and any(not isinstance(r, str) or not r for r in refs):
            return {"verdict": False,
                    "evidence_refs": [],
                    "measured": {"reason": "malformed evidence_refs"}}
    if not decision.get("policy_ref"):
        return {"verdict": None,
                "evidence_refs": [],
                "measured": {"reason": "policy_ref unmeasurable"}}
    if not refs:
        return {"verdict": None,
                "evidence_refs": [],
                "measured": {"reason": "no evidence to compare"}}
    return {"verdict": None,
            "evidence_refs": [],
            "measured": {"reason": "no policy oracle injected; stub cannot pass"}}


def compare_against_policy(task: Dict[str, Any], decision: Dict[str, Any],
                           oracle: Optional[PolicyOracle] = None) -> CheckResult:
    """Compare a decision against policy via an injectable oracle.

    Lane time: `oracle=None` -> fail-closed stub (never passes).
    Integration time: inject governor.govern / court.derive_status adapters.
    """
    if not isinstance(task, dict) or not isinstance(decision, dict):
        raise ValueError("task and decision must be dicts")
    task_id = task.get("task_id", "")
    fn = oracle or _default_policy_stub
    result = fn(task, decision)
    if not isinstance(result, dict):
        raise ValueError("policy oracle must return a dict")
    verdict = result.get("verdict")
    if verdict not in (True, False, None):
        raise ValueError("policy oracle verdict must be True/False/None")
    refs = result.get("evidence_refs", [])
    if not isinstance(refs, list):
        raise ValueError("policy oracle evidence_refs must be a list")
    measured = result.get("measured", {})
    if not isinstance(measured, dict):
        raise ValueError("policy oracle measured must be a dict")
    measured = dict(measured)
    measured["oracle"] = "injected" if oracle else "lane-stub"
    return CheckResult(task_id=task_id, tier=1, op="compare-policy",
                       passed=verdict, evidence_refs=refs, measured=measured)


# ---------------------------------------------------------------------------
# calculate — quota reconciliation arithmetic (pure)
# ---------------------------------------------------------------------------

def calculate(reservation: Dict[str, Any],
              actual: Dict[str, Any]) -> CheckResult:
    """Reconcile actual usage against reservation. Pure arithmetic, i64."""
    if not isinstance(reservation, dict) or not isinstance(actual, dict):
        raise ValueError("reservation and actual must be dicts")
    task_id = actual.get("task_id", reservation.get("task_id", ""))

    measured: Dict[str, Any] = {}
    outcomes: List[Optional[bool]] = []
    for dim in ("requests", "tokens_in", "tokens_out"):
        limit = reservation.get(f"{dim}_limit")
        used = actual.get(dim)
        if limit is None or used is None:
            outcomes.append(None)
            measured[dim] = "unmeasurable"
            continue
        assert_i64(f"reservation.{dim}_limit", limit)
        assert_i64(f"actual.{dim}", used)
        over = used - limit
        outcomes.append(over <= 0)
        measured[dim] = {"used": used, "limit": limit, "over": over}

    evidence = [content_hash({"reservation": reservation, "actual": actual})]
    return CheckResult(task_id=task_id, tier=1, op="calculate",
                       passed=_combine(outcomes), evidence_refs=evidence,
                       measured=measured)


# ---------------------------------------------------------------------------
# route_track_stop — state mechanics only (injectable backend)
# ---------------------------------------------------------------------------

# Grounded vocabularies: queue.QUEUE_STATUSES, dispatch.STATUSES (compute/),
# assignment envelope assigned->dispatched->reported->closed (SPEC §21).
_TRANSITIONS: Dict[str, Dict[str, tuple]] = {
    "assignment": {
        "assigned": ("dispatched",),
        "dispatched": ("reported",),
        "reported": ("closed",),
        "closed": (),
    },
    "queue": {
        "queued": ("dispatched", "blocked"),
        "dispatched": ("executing", "blocked"),
        "executing": ("completed", "failed", "expired", "blocked"),
        "blocked": ("queued",),
        "completed": (),
        "failed": (),
        "expired": (),
    },
    "dispatch": {
        "dispatched": ("executing",),
        "executing": ("completed", "failed", "expired"),
        "completed": (),
        "failed": (),
        "expired": (),
    },
}

_TERMINAL: Dict[str, tuple] = {
    "assignment": ("closed",),
    "queue": ("completed", "failed", "expired"),
    "dispatch": ("completed", "failed", "expired"),
}

_OP_DOMAIN = {"route": ("assignment",), "track": ("queue", "dispatch"),
              "stop": ("assignment", "queue", "dispatch")}


def route_track_stop(task: Dict[str, Any], action: Dict[str, Any],
                     backend: Optional[Callable[[str, str], bool]] = None
                     ) -> CheckResult:
    """Validate (and optionally apply) a state transition. Mechanics only.

    `action` = {"op": route|track|stop, "domain": assignment|queue|dispatch,
    "to_state": str, "reason": str}. `stop` is the kill-switch: always
    permitted into the domain's terminal states, fail-closed halt.
    Lane time: `backend=None` -> pure transition validation. Integration time:
    inject queue.mark / dispatch fold adapters as `backend(task_id, to_state)`.
    """
    if not isinstance(task, dict) or not isinstance(action, dict):
        raise ValueError("task and action must be dicts")
    task_id = task.get("task_id", "")
    op = action.get("op")
    if op not in ("route", "track", "stop"):
        raise ValueError(f"route_track_stop op: {op!r} not in route|track|stop")
    domain = action.get("domain")
    if domain not in _OP_DOMAIN[op]:
        raise ValueError(f"op {op!r} not valid for domain {domain!r}")
    to_state = action.get("to_state")
    reason = action.get("reason", "")
    if not isinstance(to_state, str) or not to_state:
        raise ValueError("action.to_state: non-empty string required")
    current = task.get("state")

    table = _TRANSITIONS[domain]
    if current not in table and not (
            op == "stop" and to_state in _TERMINAL[domain]):
        # The kill-switch fires even from an unknown current state: halting
        # is the safe direction, and the docstring promises stop is "always
        # permitted into the domain's terminal states". All other ops fail
        # closed on unknown state.
        return CheckResult(task_id=task_id, tier=1, op=op, passed=False,
                           evidence_refs=[],
                           measured={"reason": f"unknown current state {current!r}"})

    if op == "stop":
        legal = to_state in _TERMINAL[domain]
    else:
        legal = to_state in table[current]

    evidence = [content_hash({"task_id": task_id, "from": current,
                              "to": to_state, "op": op, "reason": reason})]
    measured = {"from": current, "to": to_state, "domain": domain,
                "reason": reason, "legal": legal}
    if not legal:
        return CheckResult(task_id=task_id, tier=1, op=op, passed=False,
                           evidence_refs=[], measured=measured)
    if backend is not None:
        try:
            applied = backend(task_id, to_state)
        except Exception as exc:  # backend failure -> check fails, never passes
            measured["backend_error"] = type(exc).__name__
            return CheckResult(task_id=task_id, tier=1, op=op, passed=False,
                               evidence_refs=[], measured=measured)
        measured["applied"] = bool(applied)
        if not applied:
            return CheckResult(task_id=task_id, tier=1, op=op, passed=False,
                               evidence_refs=[], measured=measured)
    return CheckResult(task_id=task_id, tier=1, op=op, passed=True,
                       evidence_refs=evidence, measured=measured)
