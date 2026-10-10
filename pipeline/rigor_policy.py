"""Machine enforcement of rigor_policy.yaml (Zack's rigor contract).

Sources: RIGOR-AUDIT.md (2026-10-10) R-1..R-12; schema map
~/workspace/dogfood/audit/SCHEMA-MAP.md §5.

``falsification.append()`` calls ``validate_entry()`` first: a
nonconforming entry is REJECTED (raise RigorPolicyViolation, a
ValueError subclass), never silently accepted -- fail-closed. The
validator returns a normalized COPY (scope defaulted); the caller's
dict is never mutated.

Grandfathering (R-9): the gate runs ONLY on new appends. It never
runs on reads, verify(), or historical entries -- the chain is
append-only and there is no rewrite API. A caller that tries to set
sealer-owned chain fields (seq, prev_hash, entry_hash, chained_at,
schema) is rejected: that is a history-rewrite attempt, fail-closed.

The yaml file is the source of truth: the validator reads
rigor_policy.yaml and drives every rule from it. A missing or
unreadable policy file fails closed (the gate cannot run without its
contract).

DIVERGENCE NOTE (2026-10-10): the working tree carries a parallel
in-progress schema-freeze shape in falsification.py (VERDICT_ENUM with
legacy spellings FIXED/OPEN/... plus synonym mapping), from the
brutal-audit rollout. This module implements Zack's contract verbatim
(evidence [PROVEN, DISPROVEN, UNKNOWN], work [DONE, IN_FLIGHT,
QUEUED, BLOCKED]; "FIXED" prose rejected on new entries; fix claims
via kind=fix-claim). Both gates run on append(); this gate runs
first. The sealed entries agree wherever both schemas overlap
(status=UNKNOWN is enum-conformant), but the two shapes need a merge
decision by the parent: canonical scope key (``scope`` here vs
``class_scope`` there), canonical verdict spelling (``evidence_verdict``
here vs ``status`` there), and whether SUPERSEDED-BY-BYPASS/WONT-FIX
kinds survive or fold into kind=claim-supersede.
"""

from __future__ import annotations

import copy
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover
    yaml = None  # type: ignore[assignment]

_POLICY_PATH = Path(__file__).resolve().parent / "rigor_policy.yaml"
_policy_cache: dict | None = None


class RigorPolicyViolation(ValueError):
    """A falsification entry violates rigor_policy.yaml. Fail-closed."""


def load_policy() -> dict:
    """Load rigor_policy.yaml (cached). Missing/unreadable -> fail-closed."""
    global _policy_cache
    if _policy_cache is not None:
        return _policy_cache
    if yaml is None:
        raise RigorPolicyViolation(
            "rigor policy: pyyaml unavailable -- the gate cannot run "
            "without its contract (fail-closed)")
    try:
        text = _POLICY_PATH.read_text(encoding="utf-8")
    except OSError as exc:
        raise RigorPolicyViolation(
            f"rigor policy: {_POLICY_PATH} unreadable ({exc}) -- the gate "
            f"cannot run without its contract (fail-closed)")
    try:
        policy = yaml.safe_load(text)
    except Exception as exc:
        raise RigorPolicyViolation(
            f"rigor policy: {_POLICY_PATH} unparsable ({exc}) -- "
            f"fail-closed")
    if not isinstance(policy, dict):
        raise RigorPolicyViolation(
            f"rigor policy: {_POLICY_PATH} is not a mapping -- fail-closed")
    _policy_cache = policy
    return policy


def _typed_verdicts(policy: dict) -> tuple[str, ...]:
    v = policy.get("verdicts", {})
    return tuple(v.get("evidence", ())) + tuple(v.get("work", ()))


def validate_entry(fields: dict) -> dict:
    """Validate a new falsification entry against the policy.

    Returns a normalized copy. Raises RigorPolicyViolation on any
    violation -- fail-closed, never silently accepted.
    """
    policy = load_policy()
    if not isinstance(fields, dict):
        raise RigorPolicyViolation(
            f"rigor policy: entry must be a mapping, got "
            f"{type(fields).__name__}")
    entry = copy.deepcopy(fields)

    # 1. Ledger (R-3, R-9): sealed chain fields are sealer-owned. A
    # caller setting them is attempting a history rewrite -> FAIL_CLOSED.
    for key in ("seq", "prev_hash", "entry_hash", "chained_at", "schema"):
        if key in entry:
            raise RigorPolicyViolation(
                f"rigor policy: chain field {key!r} is sealer-owned; "
                f"a caller setting it is a history rewrite (fail-closed)")

    # 2. Ledger (R-9): typed verdicts only on new entries. Free-prose
    # status values (the schema-map §1 list: "FIXED" prose, "OPEN",
    # full sentences in the status field) are rejected; the entry must
    # use evidence_verdict and/or work_status from the policy enum.
    allowed = set(_typed_verdicts(policy))
    for key in ("status", "verdict", "evidence_verdict", "work_status"):
        val = entry.get(key)
        if val is None:
            continue
        if val not in allowed:
            raise RigorPolicyViolation(
                f"rigor policy: {key}={val!r} is not a typed verdict; "
                f"the schema is frozen (RIGOR R-9): new entries use "
                f"evidence_verdict "
                f"{sorted(policy['verdicts']['evidence'])} and work_status "
                f"{sorted(policy['verdicts']['work'])}. "
                f"A fix claim goes through kind=fix-claim, not a "
                f"prose status.")

    # 3. Fix claims (R-1): claim id + evidence refs required; scope
    # defaults INSTANCE_ONLY; CLASS scope requires all four closure gates.
    fc = policy.get("fix_claims", {})
    kind = entry.get("kind")
    if kind == fc.get("kind", "fix-claim"):
        claim_id = entry.get("claim_id")
        if not (isinstance(claim_id, str) and claim_id.strip()):
            raise RigorPolicyViolation(
                "rigor policy: kind=fix-claim requires a non-empty "
                "claim_id (permanent claim ID, RIGOR R-1)")
        if fc.get("require_evidence_refs"):
            has_refs = (
                (isinstance(entry.get("evidence_ids"), list)
                 and any(isinstance(x, str) and x.strip()
                         for x in entry["evidence_ids"]))
                or (isinstance(entry.get("evidence"), list)
                    and len(entry["evidence"]) > 0)
                or (isinstance(entry.get("fix_evidence"), str)
                    and entry["fix_evidence"].strip())
            )
            if not has_refs:
                raise RigorPolicyViolation(
                    "rigor policy: kind=fix-claim requires evidence refs "
                    "(evidence_ids list, or non-empty evidence list, or "
                    "non-empty fix_evidence) (RIGOR R-1)")
        # Canonical scope key is `scope`; `class_scope` is the
        # audit-rollout spelling -- accepted and normalized (see
        # DIVERGENCE NOTE).
        scope = entry.get("scope", entry.get("class_scope",
                                             fc.get("default_scope")))
        allowed_scopes = fc.get("class_scope_values", [])
        if scope not in allowed_scopes:
            raise RigorPolicyViolation(
                f"rigor policy: scope={scope!r} not in {allowed_scopes}")
        if scope == "CLASS":
            ev = entry.get("class_closure_evidence") or {}
            missing = [g for g in fc.get("class_closure_requires", [])
                       if g not in ev]
            if missing:
                raise RigorPolicyViolation(
                    "rigor policy: CLASS scope requires "
                    "class_closure_evidence for all gates; missing "
                    f"{missing} (RIGOR R-1: proofs verify the instance, "
                    f"never the class)")
        entry["scope"] = scope

    # 4. Later bypass (R-1): a bypass supersedes the original claim in
    # the SAME book -- original receipt preserved (never edited), link
    # to the defeating probe required.
    if kind == "claim-supersede" or entry.get("supersedes_claim_id"):
        if not (isinstance(entry.get("claim_id"), str)
                and entry["claim_id"].strip()):
            raise RigorPolicyViolation(
                "rigor policy: a bypass record needs its own claim_id")
        if not (isinstance(entry.get("supersedes_claim_id"), str)
                and entry["supersedes_claim_id"].strip()):
            raise RigorPolicyViolation(
                "rigor policy: later_bypass requires supersedes_claim_id "
                "(SUPERSEDE_ORIGINAL_CLAIM; the original receipt is "
                "preserved, never edited)")
        if not (isinstance(entry.get("defeating_probe_ref"), str)
                and entry["defeating_probe_ref"].strip()):
            raise RigorPolicyViolation(
                "rigor policy: later_bypass requires defeating_probe_ref "
                "(require_link_to_defeating_probe, RIGOR R-1)")

    # 5. Detectors (R-6): no detector lands without a named consumer,
    # an enforcement policy, and a negative test. Advisory-only must
    # be explicit.
    det = policy.get("detectors", {})
    if kind == "detector":
        if det.get("require_consumer") and not entry.get("consumer"):
            raise RigorPolicyViolation(
                "rigor policy: kind=detector requires a named consumer "
                "(RIGOR R-6: a detector with no consumer is audit trail, "
                "not a control)")
        if det.get("require_enforcement_policy") \
                and not entry.get("enforcement_policy"):
            raise RigorPolicyViolation(
                "rigor policy: kind=detector requires enforcement_policy "
                "(RIGOR R-6)")
        if det.get("require_negative_test") \
                and not entry.get("negative_test_ref"):
            raise RigorPolicyViolation(
                "rigor policy: kind=detector requires negative_test_ref "
                "(RIGOR R-6)")
        if entry.get("advisory_only") and det.get(
                "advisory_only_must_be_explicit") \
                and not entry.get("advisory_explicit"):
            raise RigorPolicyViolation(
                "rigor policy: advisory-only detectors must be explicit "
                "(advisory_explicit) (RIGOR R-6)")

    # 6. Artifacts (R-8): unsigned provenance has verification power
    # NONE and must disclose that it is unsigned.
    art = policy.get("artifacts", {})
    if kind == "artifact-export":
        unsigned_cfg = art.get("unsigned_provenance", {})
        if not entry.get("signature") \
                and unsigned_cfg.get("must_disclose_unsigned") \
                and not entry.get("unsigned_disclosed"):
            raise RigorPolicyViolation(
                "rigor policy: unsigned artifact export must disclose "
                "unsigned_disclosed=true (verification_power NONE; "
                "RIGOR R-8: unsigned 'provenance' invites misreading)")

    return entry


def integrity_status(checkpoint: dict | None) -> str:
    """Integrity status of the falsification log (R-3).

    The policy rule: missing external checkpoint -> "UNKNOWN", never
    "PROVEN". ``checkpoint`` is None when no external checkpoint
    exists, or {"seq": int, "head_hash": str, "matches_log": bool}.
    - None -> "UNKNOWN" (nothing outside the writer's write domain
      holds the head, so no tamper-evidence claim is honest)
    - matches_log False -> "MISMATCH"
    - matches_log True -> "VERIFIED" (verified against the checkpoint
      only; the checkpoint's own independence is the operator's claim,
      not this function's)
    """
    if checkpoint is None:
        return "UNKNOWN"
    return "VERIFIED" if checkpoint.get("matches_log") else "MISMATCH"
