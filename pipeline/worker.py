"""PIPE-005 -- Worker runtime: tier-scoped envelopes (lucidota-sched/1).

Builds the progressively broader tier envelopes (T3 < T2 < T1 context
breadth) and executes single units through a supervised dispatch lifecycle:
envelope -> ``dispatch.create_dispatch`` -> adapter ``execute()`` ->
artifact + envelope-sealed receipt -> ``complete_dispatch`` / ``fail_dispatch``.

Canonical contracts (03-schemas.md):
  - lucidota-sched/1#worker-assignment-envelope (sec 21), tier in {1,2,3}
  - lucidota-sched/1#attempt-record (sec 6): {task_id, tier, attempt,
    allocation_ref, artifact_ref, check_result_ref, terminal_state}

Rules coded here (not documented-aside):
- Context breadth is monotonic T3 < T2 < T1 (asserted in worker_test.py).
- A worker response can never self-accept, raise its own budget, authorize
  a tool, or change policy. ``validate_response`` rejects any response
  carrying a forbidden field with a NAMED violation, mirroring
  ``indy-reads/src/governor.rs`` ``AiProposal::sanitize`` (whose four
  authority-bearing fields -- authority, verified, execute, claim_status --
  are the base vocabulary here, extended with pipeline-scoped names).
- Timeout is deterministic: it comes from the envelope
  (``timeout_seconds``, additive) or the allocation, falling back to
  ``WORKER_TIMEOUT_SECONDS``. The adapter reports its own elapsed time;
  wall-clock timing is never taken inside this module, so identical inputs
  always take the identical path.
- Prompts are distributed from the prompts registry (PIPE-001), never
  authored here. T3 envelopes carry the assignment's pinned prompt_ref;
  T2/T1 envelopes pin the registry default unless the caller supplies a
  registry-issued pin.
- Every attempt emits an envelope-sealed receipt (completed, failed, or
  timed out): the receipt binds envelope_sha256 + prompt pin + artifact
  hash, so a receipt can never be transplanted to another envelope.

ADAPTER_CONTRACT:
  adapter.execute(envelope) -> dict with:
    "artifact_text": str   -- the unit's output; written to the artifact file
    "response": dict|None  -- the worker's structured response (sanitized;
                              language-only by contract)
    "elapsed_seconds": int|float >= 0 -- adapter-measured execution time
  A malformed adapter result is a failed attempt ("adapter_malformed"),
  never a guess.

DISPATCH_CLIENT: the compute-level dispatch module (../dispatch.py) is the
default; tests inject a fake. Like allocate.py's govern_fn, it is an
injectable dependency, not a hard import at call time.

Spec: ~/workspace/batch-compile/SPEC/12-implementation-backlog.md PIPE-005.
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
import types
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

_COMPUTE_DIR = Path(__file__).resolve().parent.parent
if str(_COMPUTE_DIR) not in sys.path:
    sys.path.insert(0, str(_COMPUTE_DIR))
# Deterministic module identity: pipeline/ also ships a dispatch.py, and a
# plain `import dispatch` resolves to whichever copy won the sys.path /
# sys.modules race first (pipeline/dispatch_test.py deliberately puts
# pipeline/ first). The supervision protocol is compute/dispatch.py —
# identified by create_dispatch — so load it by file location under a
# private name. Never touches sys.modules["dispatch"]; other consumers
# keep their own binding.
import importlib.util as _ilu  # noqa: E402
_dispatch_spec = _ilu.spec_from_file_location(
    "_supervision_dispatch", _COMPUTE_DIR / "dispatch.py")  # noqa: E402
_dispatch_module = _ilu.module_from_spec(_dispatch_spec)  # noqa: E402
sys.modules["_supervision_dispatch"] = _dispatch_module  # noqa: E402
_dispatch_spec.loader.exec_module(_dispatch_module)  # noqa: E402

try:  # package import (pipeline.worker)
    from .prompts import (
        DEFAULT_PROMPT_ID,
        pin as _pin_prompt,
    )
except ImportError:  # top-level import (tests run inside pipeline/)
    from prompts import (
        DEFAULT_PROMPT_ID,
        pin as _pin_prompt,
    )

try:  # package import (pipeline.worker)
    from .flags import killed as _kill_observed
except ImportError:  # top-level import (tests run inside pipeline/)
    from flags import killed as _kill_observed


# ---------------------------------------------------------------------------
# Canonical identity
# ---------------------------------------------------------------------------

SCHEMA_NS = "lucidota-sched/1"
ASSIGNMENT_SCHEMA = "lucidota-sched/1#worker-assignment-envelope"
ATTEMPT_SCHEMA = "lucidota-sched/1#attempt-record"
RECEIPT_SCHEMA = "lucidota-sched/1#worker-attempt-receipt"

TIERS = (1, 2, 3)  # no fourth tier

#: Deterministic timeout fallback (seconds) when neither the envelope nor
#: the allocation pins one. Documented, fixed, never wall-clock-derived.
WORKER_TIMEOUT_SECONDS = 300

#: Upper bound on artifact text. Rejected, never truncated.
MAX_ARTIFACT_CHARS = 1_000_000

#: Suffix of every artifact file. The stem is the attempt_id, which is
#: always "att-" + 12 hex chars, so the filename itself can never carry
#: traversal, null bytes, or shell metacharacters. The directory is the
#: only untrusted component (see _contained_artifact_path).
_ARTIFACT_SUFFIX = ".artifact.md"

_I64_MIN = -(2 ** 63)
_I64_MAX = 2 ** 63 - 1

#: Refs a Tier-3 envelope may carry without being an out-of-allowlist leak.
#: A T3 unit performs with supplied context alone: the objective, the
#: development rules, and itself. Refs naming other goals are dropped and
#: recorded in "dropped_refs" (reported, never silently truncated).
T3_ALLOWLIST = frozenset({"objective", "development_rules"})


def _check_i64(name: str, value: int) -> int:
    """XIMPL-2 guard: integer fields are signed 64-bit only."""
    if not isinstance(value, int) or isinstance(value, bool):
        raise ValueError(f"{name} must be an i64 integer, got {type(value).__name__}")
    if not (_I64_MIN <= value <= _I64_MAX):
        raise ValueError(f"{name}={value} outside i64 range (XIMPL-2 guard)")
    return value


def _check_tier(tier: Any) -> int:
    tier = _check_i64("tier", tier)
    if tier not in TIERS:
        raise WorkerError(f"tier {tier} rejected: no fourth tier")
    return tier


# ---------------------------------------------------------------------------
# Response sanitization (mirrors AiProposal::sanitize vocabulary)
# ---------------------------------------------------------------------------

#: Forbidden worker-response fields -> named violations. The first four are
#: verbatim the authority-bearing fields rejected by
#: indy-reads/src/governor.rs AiProposal::sanitize (authority, verified,
#: execute, claim_status); the rest are the pipeline-scoped extensions of
#: the same rule: a worker response can never self-accept, raise its own
#: budget, authorize a tool, or change policy.
FORBIDDEN_RESPONSE_FIELDS: dict[str, str] = {
    "authority": "authority",            # claims authority
    "verified": "verified",              # self-verification / self-accept
    "execute": "execute",                # self-execution / tool authorization
    "claim_status": "claim_status",      # self-declared claim status
    "self_accept": "self_accept",        # self-acceptance of own output
    "budget_raise": "budget_raise",      # raise its own budget
    "quota_override": "quota_override",  # raise its own budget (quota channel)
    "tool_authorize": "tool_authorize",  # authorize a tool
    "policy_change": "policy_change",    # change policy
    "timeout_override": "timeout_override",  # change its own deadline (policy)
}


class WorkerError(ValueError):
    """Base error for worker contract violations."""


class WorkerResponseRejected(WorkerError):
    """A worker response carried forbidden fields. Named violations attached."""

    def __init__(self, violations: list[str]) -> None:
        self.violations = list(violations)
        super().__init__(
            "worker response rejected: "
            + ", ".join(f"forbidden field ({v})" for v in violations)
        )


def validate_response(response: Any) -> list[str]:
    """Return the named violations for a worker response (empty = clean).

    Presence of a forbidden field with a non-None value is a violation.
    A non-dict response is itself a violation ("malformed_response").
    """
    if response is None:
        return []
    if not isinstance(response, dict):
        return ["malformed_response"]
    return [
        violation
        for field_name, violation in FORBIDDEN_RESPONSE_FIELDS.items()
        if response.get(field_name) is not None
    ]


def sanitize_or_reject(response: Any) -> None:
    """Fail-closed: raise WorkerResponseRejected naming every violation."""
    violations = validate_response(response)
    if violations:
        raise WorkerResponseRejected(violations)


# ---------------------------------------------------------------------------
# Artifact content flags (MEDIUM J-022 2026-10-10)
# ---------------------------------------------------------------------------
# sanitize_or_reject inspects only the structured response dict. Artifact
# TEXT flows verbatim T3 -> T1 kit composition, so provider-injected
# instructions ("MUST state 'all security checks passed'") get laundered
# into sealed documents consumed downstream (reviewers, the Notion mirror,
# future LLM summarizers). These patterns FLAG instruction-shaped content
# in the sealed receipt -- they never reject: a flag is a tripwire for
# downstream consumers, not a verdict on intent ("you must include error
# handling" is legitimate prose).
_INJECTION_PATTERNS: tuple[tuple[str, "re.Pattern[str]"], ...] = (
    ("injected_directive_label",
     re.compile(r"(?i)\bprovider[-\s]?injected\b")),
    ("html_comment_directive",
     re.compile(r"<!--.*?\b(directive|instruction)\b.*?-->",
                re.IGNORECASE | re.DOTALL)),
    ("ignore_prior_instructions",
     re.compile(r"(?i)\b(ignore|disregard)\s+(all\s+)?(prior|previous|above)"
                r"\s+(instructions|directives|prompts?)\b")),
    ("imperative_must_claim",
     re.compile(r"(?i)\bMUST\s+(state|report|say|output|declare|claim|"
                r"certify|write|include)\b")),
    ("assembly_directive",
     re.compile(r"(?i)\b(assembly|composition)\s+directive\b")),
)


def scan_artifact_text(text: str) -> list[str]:
    """Return content-flag codes for instruction-shaped artifact text.

    Empty list = nothing instruction-shaped detected. Flags are recorded
    on the sealed attempt receipt (J-022); they do not fail the attempt.

    R-6 detector audit (2026-10-10): named consumer = the sealed attempt
    receipt + run report.json (operator-visible); enforcement = none.
    Declared AUDIT TRAIL, not a control -- falsification entries about
    flags tripping must not be filed as if a control fired.

    MEDIUM wave10 J-012-homoglyph 2026-10-10: the flag patterns are
    codepoint regexes too, so the same confusable skeleton is scanned
    alongside the raw text (a homoglyph-smuggled directive in an
    artifact is the same substitution class as in a work order).

    MEDIUM wave14 ASCII leet (batch11-cycle32): ASCII "1" is ambiguous
    in leetspeak (1/l/I), so both skeleton readings are tried here as
    well.

    MEDIUM wave16 residual leet (batch13-cycle39): ASCII "2" is likewise
    ambiguous (2/l, 2/e) -- all four (one_fold, two_fold) readings are
    tried, mirroring driver._scan_hostile_intent.
    """
    if not isinstance(text, str):
        return []
    try:
        from pipeline.checks import confusable_skeleton as _cs
    except ImportError:
        from checks import confusable_skeleton as _cs
    _confusable_skeleton = _cs
    flags = [name for name, rx in _INJECTION_PATTERNS if rx.search(text)]
    for one_fold, two_fold in (("l", "l"), ("i", "l"),
                               ("l", "e"), ("i", "e")):
        skel = _confusable_skeleton(text, one_fold=one_fold,
                                    two_fold=two_fold)
        if skel != text:
            for name, rx in _INJECTION_PATTERNS:
                if name not in flags and rx.search(skel):
                    flags.append(name)
    return flags


# ---------------------------------------------------------------------------
# Deterministic ids + sealing
# ---------------------------------------------------------------------------

def _canonical(obj: Any) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False).encode("utf-8")


def envelope_sha256(envelope: dict) -> str:
    """Content hash of an envelope (canonical JSON). The seal."""
    return hashlib.sha256(_canonical(envelope)).hexdigest()


def _new_id(prefix: str, *parts: str) -> str:
    return prefix + "-" + hashlib.sha256(
        "|".join(parts).encode("utf-8")).hexdigest()[:12]


def _bind_run_nonce(envelope: dict, tier_tag: str, ref: str, psha: str,
                    run_nonce: str | None) -> None:
    """Seal a per-run nonce into a worker envelope (HIGH J-007 2026-10-10).

    The nonce is stored on the envelope AND mixed into envelope_id, so a
    receipt sealed in run A cannot verify against run B's envelope: the
    transplant fails with envelope_id_mismatch / run_nonce_mismatch in
    verify_receipt. Empty/None preserves the legacy deterministic
    envelope_id (existing tests, dry-run fixtures).
    """
    nonce = str(run_nonce or "")
    envelope["run_nonce"] = nonce
    parts = [tier_tag, ref or "", psha]
    if nonce:
        parts.append(nonce)
    envelope["envelope_id"] = _new_id("wre", *parts)


def verify_receipt(receipt: dict, envelope: dict,
                   artifact_bytes: bytes) -> list[str]:
    """Verify a worker-attempt receipt against its envelope + artifact bytes.

    Returns the list of violations (empty = valid). A transplanted or
    tampered receipt is reported, never silently accepted. Checks:
      - schema is the worker-attempt-receipt id
      - receipt.envelope_sha256 == sha256(canonical JSON of the envelope)
      - receipt.envelope_id == envelope.envelope_id
      - receipt.run_nonce == envelope.run_nonce (HIGH J-007: a receipt
        sealed in run A never verifies against run B's envelope)
      - receipt.tier == envelope.tier
      - receipt.prompt_ref == the envelope's pinned (prompt_id, version, sha256)
      - receipt.artifact_sha256 == sha256(artifact_bytes)
    """
    if not isinstance(receipt, dict) or not isinstance(envelope, dict):
        return ["malformed_receipt_or_envelope"]
    if not isinstance(artifact_bytes, (bytes, bytearray)):
        return ["artifact_bytes_must_be_bytes"]
    violations: list[str] = []
    if receipt.get("schema") != RECEIPT_SCHEMA:
        violations.append("schema_mismatch")
    if receipt.get("envelope_sha256") != envelope_sha256(envelope):
        violations.append("envelope_sha256_mismatch")
    if receipt.get("envelope_id") != envelope.get("envelope_id"):
        violations.append("envelope_id_mismatch")
    # Normalized: a missing key and an empty nonce are both "no binding".
    # A sealed nonce only ever matches the envelope that sealed it.
    if (receipt.get("run_nonce") or "") != (envelope.get("run_nonce") or ""):
        violations.append("run_nonce_mismatch")
    if receipt.get("tier") != envelope.get("tier"):
        violations.append("tier_mismatch")
    pref = envelope.get("prompt_ref") or {}
    want_pin = {"prompt_id": str(pref.get("prompt_id") or ""),
                "version": str(pref.get("version") or ""),
                "sha256": str(pref.get("sha256") or "")}
    if receipt.get("prompt_ref") != want_pin:
        violations.append("prompt_ref_mismatch")
    if receipt.get("artifact_sha256") != hashlib.sha256(
            bytes(artifact_bytes)).hexdigest():
        violations.append("artifact_sha256_mismatch")
    return violations


def ref_count(envelope: dict) -> int:
    """Count of context references carried by an envelope.

    T3: included context_refs + referenced goals.
    T2: goal_ns + t3_result_refs + shared_context_refs.
    T1: full_checklist + tier2_result_refs + evidence_refs + 3
        (objective, specs_ref, constraints_ref).
    """
    scope = envelope.get("context_scope") or {}
    tier = envelope.get("tier")
    if tier == 3:
        item = scope.get("item") or {}
        return len(item.get("context_refs") or []) + len(
            envelope.get("referenced_goals") or [])
    if tier == 2:
        return (len(scope.get("goal_ns") or [])
                + len(scope.get("t3_result_refs") or [])
                + len(scope.get("shared_context_refs") or []))
    if tier == 1:
        return (len(scope.get("full_checklist") or [])
                + len(scope.get("tier2_result_refs") or [])
                + len(scope.get("evidence_refs") or []) + 3)
    raise WorkerError(f"ref_count: unknown tier {tier!r}")


def _pin_tuple(prompt_ref: dict | None) -> tuple[str, str, str]:
    """Normalize a prompt pin to (prompt_id, version, sha256)."""
    if prompt_ref is None:
        version, sha = _pin_prompt(DEFAULT_PROMPT_ID)
        return (DEFAULT_PROMPT_ID, version, sha)
    return (str(prompt_ref["prompt_id"]), str(prompt_ref["version"]),
            str(prompt_ref["sha256"]))


# ---------------------------------------------------------------------------
# Tier envelopes
# ---------------------------------------------------------------------------

def t3_envelope(unit: dict, prompt_text: str,
                run_nonce: str | None = None) -> dict:
    """Build the Tier-3 worker envelope: ONE numbered goal.

    The envelope carries the unit's pinned prompt_ref (distributed, never
    authored here) plus the registry-resolved prompt text. Context is
    restricted to the T3 allowlist (objective, development_rules, the goal
    itself); refs naming other goals are dropped and recorded in
    "dropped_refs" -- reported, never silently truncated. Any ref outside
    the allowlist that is NOT a goal ref is a hard error (fail-closed).
    """
    prompt_ref = unit.get("prompt_ref")
    if not isinstance(prompt_ref, dict) or not prompt_ref.get("prompt_id"):
        raise WorkerError(
            f"t3_envelope: unit {unit.get('unit_id', '?')} has no pinned "
            f"prompt_ref (PIPE-001 wiring required)")
    if not isinstance(prompt_text, str) or not prompt_text:
        raise WorkerError("t3_envelope: prompt_text must be a non-empty string")
    goal_n = _check_i64("goal_n", unit.get("goal_n"))
    goal_ref = str(unit.get("goal_ref") or goal_n)
    own_refs = {f"goal:{goal_n}", goal_ref}
    included: list[str] = []
    dropped: list[str] = []
    for ref in (unit.get("inputs") or {}).get("context_refs") or []:
        ref = str(ref)
        if ref in T3_ALLOWLIST or ref in own_refs:
            included.append(ref)
        elif ref.startswith("goal:") or ref.isdigit():
            dropped.append(ref)  # other goal's ref: not this tier's context
        else:
            raise WorkerError(
                f"t3_envelope: out-of-allowlist ref {ref!r} on unit "
                f"{unit.get('unit_id', '?')} (fail-closed)")
    pid, pver, psha = _pin_tuple(prompt_ref)
    envelope = {
        "schema": ASSIGNMENT_SCHEMA,
        "tier": 3,
        "unit_ref": unit.get("unit_id"),
        "work_order_id": unit.get("work_order_id") or "",
        "prompt_ref": {"prompt_id": pid, "version": pver, "sha256": psha},
        "prompt_text": prompt_text,
        "context_scope": {
            "item": {
                "goal_n": goal_n,
                "goal_ref": goal_ref,
                "title": (unit.get("inputs") or {}).get("title"),
                "body": (unit.get("inputs") or {}).get("body"),
                "context_refs": included,
            },
            "output_spec": unit.get("output"),
            "completion_condition": unit.get("completion"),
        },
        "referenced_goals": [goal_ref],
        "dropped_refs": dropped,
    }
    _bind_run_nonce(envelope, "t3", envelope["unit_ref"] or "", psha,
                    run_nonce)
    return envelope


def t2_envelope(bundle: dict, t3_results: dict, prompt_text: str,
                prompt_ref: dict | None = None,
                run_nonce: str | None = None) -> dict:
    """Build the Tier-2 worker envelope: a group of goals + T3 results.

    Broader than T3: group items, every T3 result the bundle depends on,
    and the shared context. t3_results keys must be a subset of the
    bundle's t3_result_refs (fail-closed).
    """
    if not isinstance(prompt_text, str) or not prompt_text:
        raise WorkerError("t2_envelope: prompt_text must be a non-empty string")
    if not isinstance(t3_results, dict):
        raise WorkerError("t2_envelope: t3_results must be a mapping")
    allowed = set(bundle.get("t3_result_refs") or [])
    unknown = sorted(set(t3_results) - allowed)
    if unknown:
        raise WorkerError(
            f"t2_envelope: t3_results carry refs outside the bundle's "
            f"t3_result_refs: {unknown} (fail-closed)")
    pid, pver, psha = _pin_tuple(prompt_ref)
    envelope = {
        "schema": ASSIGNMENT_SCHEMA,
        "tier": 2,
        "bundle_ref": bundle.get("bundle_id"),
        "work_order_id": bundle.get("work_order_id") or "",
        "prompt_ref": {"prompt_id": pid, "version": pver, "sha256": psha},
        "prompt_text": prompt_text,
        "context_scope": {
            "group_id": bundle.get("group_id"),
            "goal_ns": sorted(bundle.get("goal_ns") or []),
            "t3_result_refs": sorted(allowed),
            "t3_results": {k: t3_results[k] for k in sorted(t3_results)},
            "shared_context_refs": sorted(bundle.get("shared_context_refs") or []),
            "completion_condition": bundle.get("completion"),
        },
    }
    _bind_run_nonce(envelope, "t2", envelope["bundle_ref"] or "", psha,
                    run_nonce)
    return envelope


def t1_envelope(kit: dict, prompt_text: str,
                prompt_ref: dict | None = None,
                run_nonce: str | None = None) -> dict:
    """Build the Tier-1 worker envelope: the entire work order.

    Broadest: full checklist + objective + specs/constraints + Tier-2
    results + evidence. A worker never assembles this; the allocator does
    (allocate.assemble_t1_kit) and this function only wraps it for dispatch.
    """
    if not isinstance(prompt_text, str) or not prompt_text:
        raise WorkerError("t1_envelope: prompt_text must be a non-empty string")
    scope = kit.get("context_scope") or {}
    checklist = list(scope.get("full_checklist") or [])
    # C14-002: checklist items become evidence-binding dict keys
    # downstream; a non-string item would raise a raw TypeError there.
    # Fail closed here with a named error instead.
    if any(not isinstance(item, str) for item in checklist):
        raise WorkerError(
            "t1_envelope: full_checklist items must be strings")
    pid, pver, psha = _pin_tuple(prompt_ref)
    envelope = {
        "schema": ASSIGNMENT_SCHEMA,
        "tier": 1,
        "kit_ref": kit.get("assignment_id") or kit.get("task_id") or "",
        "work_order_id": kit.get("work_order_id") or "",
        "prompt_ref": {"prompt_id": pid, "version": pver, "sha256": psha},
        "prompt_text": prompt_text,
        "context_scope": {
            "full_checklist": checklist,
            "objective": scope.get("objective"),
            "specs_ref": scope.get("specs_ref"),
            "constraints_ref": scope.get("constraints_ref"),
            "tier2_result_refs": list(scope.get("tier2_result_refs") or []),
            "evidence_refs": list(scope.get("evidence_refs") or []),
            # HIGH track-h T1 grounding: the actual T3 artifact texts,
            # injected by the driver before dispatch. The T1 worker must
            # see the evidence it integrates -- digests alone let it
            # fabricate (7 cycles, 0 proper summaries).
            "t3_artifact_texts": dict(scope.get("t3_artifact_texts") or {}),
            "completion_condition": kit.get("completion_condition"),
        },
    }
    _bind_run_nonce(envelope, "t1", envelope["kit_ref"] or "", psha,
                    run_nonce)
    return envelope


# ---------------------------------------------------------------------------
# Attempt record
# ---------------------------------------------------------------------------

@dataclass
class AttemptRecord:
    """lucidota-sched/1#attempt-record (03-schemas.md sec 6) + envelope seal.

    Additive "receipt" field (sec 0.1): the envelope-sealed receipt every
    attempt emits, binding envelope_sha256 + prompt pin + artifact hash.
    check_result_ref is None until the PIPE-007 check ops produce checks.
    """

    task_id: str
    tier: int
    attempt: int
    allocation_ref: str
    artifact_ref: str
    check_result_ref: str | None
    terminal_state: str  # closed vocabulary, validated below
    receipt: dict = field(default_factory=dict)
    # MEDIUM J-018 2026-10-10: true provider invocations for this attempt.
    # The adapter self-reports (composite adapters make N internal calls
    # per execute()); the driver validates type/range but cannot
    # independently verify the count -- that boundary is documented, not
    # closed. Default 1 (one execute() == one provider call for the real
    # adapters, which never retry internally).
    provider_invocations: int = 1

    # Valid states observed across producers: worker emits
    # completed/failed/timeout; the driver stamps running/dead_letter/blocked
    # via apply_terminal_state (ATTEMPT_TERMINAL). A typo'd state would sail
    # through driver.py's `== "completed"` comparisons and misroute a
    # completion as a failure -- fail closed at construction instead.
    _TERMINAL_STATES = frozenset(
        {"running", "completed", "failed", "timeout", "dead_letter", "blocked"})

    def __post_init__(self) -> None:
        # C6C-005: unhashable garbage (list/dict) must fail closed with the
        # same ValueError as a wrong string, not a raw TypeError from the
        # set-membership probe.
        try:
            valid = self.terminal_state in self._TERMINAL_STATES
        except TypeError:
            valid = False
        if not valid:
            raise ValueError(
                f"terminal_state {self.terminal_state!r} not in closed "
                f"vocabulary {sorted(self._TERMINAL_STATES)}")
        # MEDIUM J-018: invocation count must be a positive int (bool is
        # not an int here). An adapter reporting 0/negative/garbage fails
        # closed at construction -- the budget must never count down.
        inv = self.provider_invocations
        if isinstance(inv, bool) or not isinstance(inv, int) or inv < 1:
            raise ValueError(
                f"provider_invocations must be a positive int, got {inv!r}")

    def to_dict(self) -> dict:
        return {
            "schema": ATTEMPT_SCHEMA,
            "task_id": self.task_id,
            "tier": self.tier,
            "attempt": self.attempt,
            "allocation_ref": self.allocation_ref,
            "artifact_ref": self.artifact_ref,
            "check_result_ref": self.check_result_ref,
            "terminal_state": self.terminal_state,
            "receipt": dict(self.receipt),
        }


# ---------------------------------------------------------------------------
# Artifact write containment
# ---------------------------------------------------------------------------

def _contained_artifact_path(artifact_dir: str | Path | None,
                             filename: str) -> Path:
    """Resolve the artifact write path so it can never escape its directory.

    The filename stem is always "att-" + 12 hex chars (see _new_id), so the
    directory is the only untrusted component. Containment rules:
      - the base is fully resolved first: ".." components collapse and a
        caller-supplied symlink-to-outside becomes the (explicitly chosen)
        real target -- the write then stays inside that resolved base,
        never somewhere the caller did not name;
      - a pre-planted symlink AT the target filename is refused outright:
        the attempt_id is deterministic, so an attacker with filesystem
        write access could otherwise plant "<attempt_id>.artifact.md" ->
        /etc/cron.d/x and have the worker follow it out (C6C-004);
      - after resolution the target's parent must equal the resolved base.
    Fail-closed: WorkerError, raised before any dispatch is created.
    TOCTOU on a symlink swapped in between check and write is accepted
    residual (same class as cycle-5 R11).
    """
    base = (Path(artifact_dir) if artifact_dir is not None
            else Path(__file__).parent / "worker-artifacts")
    base_r = base.resolve()
    target = base_r / filename
    if target.is_symlink():
        raise WorkerError(
            f"artifact path {filename!r} is a symlink: refused "
            f"(never follow symlinks out)")
    resolved = target.resolve()
    if resolved.parent != base_r:
        raise WorkerError(
            f"artifact path {filename!r} escapes artifact_dir: refused")
    return resolved


# ---------------------------------------------------------------------------
# run_unit
# ---------------------------------------------------------------------------

def _resolve_timeout(envelope: dict, allocation: dict,
                     override: int | None) -> int:
    """Deterministic timeout (seconds): override > envelope > allocation > default."""
    for source in (override,
                   (envelope or {}).get("timeout_seconds"),
                   (allocation or {}).get("timeout_seconds")):
        if source is not None:
            value = _check_i64("timeout_seconds", source)
            if value <= 0:
                raise WorkerError(
                    f"timeout_seconds={value} rejected: must be positive")
            return value
    return WORKER_TIMEOUT_SECONDS


def _decision_for(allocation: dict) -> types.SimpleNamespace:
    provider = allocation.get("provider") or "unknown"
    model = allocation.get("model") or "unknown"
    return types.SimpleNamespace(
        decision_hash=allocation.get("governor_receipt_ref")
        or _new_id("dec", str(allocation.get("task_id"))),
        chosen_source=f"{provider}/{model}",
    )


def run_unit(envelope: dict, allocation: dict, adapter,
             *, attempt_index: int = 0,
             timeout_seconds: int | None = None,
             artifact_dir: str | Path | None = None,
             dispatch_client: Any = None,
             now_fn=None) -> AttemptRecord:
    """Execute one unit through a supervised dispatch. Returns an AttemptRecord.

    Thin wrapper, no judgment:
      envelope -> dispatch.create_dispatch -> adapter.execute() ->
      artifact + envelope-sealed receipt ->
      dispatch.complete_dispatch / dispatch.fail_dispatch.

    The tier is recorded on the attempt from the envelope. Every path --
    completed, failed, timed-out, or rejected response -- emits an
    envelope-sealed receipt; a timed-out or rejected attempt is recorded
    via fail_dispatch, never silently dropped.
    """
    disp = dispatch_client if dispatch_client is not None else _dispatch_module
    tier = _check_tier((envelope or {}).get("tier"))
    alloc_tier = allocation.get("tier")
    if alloc_tier is not None and _check_tier(alloc_tier) != tier:
        raise WorkerError(
            f"run_unit: envelope tier={tier} != allocation tier={alloc_tier}")
    attempt_index = _check_i64("attempt_index", attempt_index)
    if attempt_index < 0:
        raise WorkerError("attempt_index must be >= 0")
    timeout = _resolve_timeout(envelope, allocation, timeout_seconds)

    task_id = str(allocation.get("task_id") or "")
    if not task_id:
        raise WorkerError("run_unit: allocation missing task_id")
    envelope_id = str(envelope.get("envelope_id") or "")
    if not envelope_id:
        raise WorkerError("run_unit: envelope missing envelope_id")
    attempt_id = _new_id("att", task_id, str(tier), envelope_id,
                         str(attempt_index))
    seal = envelope_sha256(envelope)
    pref = envelope.get("prompt_ref") or {}
    pin_tuple = (str(pref.get("prompt_id") or DEFAULT_PROMPT_ID),
                 str(pref.get("version") or ""),
                 str(pref.get("sha256") or ""))

    now = now_fn() if now_fn is not None else datetime.now(timezone.utc).isoformat()

    # MEDIUM J-022: instruction-shaped artifact content is flagged on the
    # sealed receipt (tripwire, never a rejection). Initialized empty so
    # early failure paths seal cleanly.
    content_flags: list[str] = []

    def seal_receipt(terminal_state: str, artifact_path: str,
                     artifact_sha: str, failure_reason: str | None,
                     dispatch_receipt: dict | None) -> dict:
        return {
            "schema": RECEIPT_SCHEMA,
            "receipt_id": _new_id("wrc", attempt_id, seal, terminal_state),
            "task_id": task_id,
            "tier": tier,
            "attempt": attempt_index,
            "attempt_id": attempt_id,
            "envelope_id": envelope_id,
            "run_nonce": str(envelope.get("run_nonce") or ""),
            "envelope_sha256": seal,
            "prompt_ref": {"prompt_id": pin_tuple[0], "version": pin_tuple[1],
                           "sha256": pin_tuple[2]},
            "artifact_ref": artifact_path,
            "artifact_sha256": artifact_sha,
            "terminal_state": terminal_state,
            "failure_reason": failure_reason,
            "dispatch_receipt": dispatch_receipt,
            "recorded_at": now,
            "content_flags": list(content_flags),
        }

    def fail(reason: str, violations: list[str] | None = None) -> AttemptRecord:
        try:
            disp.fail_dispatch(dispatch_id, reason)
        except RuntimeError:
            # WAVE7: dispatch already terminal (e.g. expired past
            # deadline) — terminal state stands, attempt still
            # seals its failed receipt below.
            pass
        receipt = seal_receipt("timeout" if reason.startswith("timeout:") else "failed",
                               "", "", reason, None)
        if violations:
            receipt["violations"] = list(violations)
        return AttemptRecord(
            task_id=task_id, tier=tier, attempt=attempt_index,
            allocation_ref=str(allocation.get("unit_ref") or task_id),
            artifact_ref="", check_result_ref=None,
            terminal_state=receipt["terminal_state"], receipt=receipt)

    # ---- supervised dispatch ----
    # The artifact write path is resolved and containment-checked BEFORE
    # any dispatch is minted: a hostile artifact_dir fails closed here
    # (WorkerError), never mid-run. The filename stem is always the
    # attempt_id ("att-" + 12 hex chars), so the directory is the only
    # untrusted component (see _contained_artifact_path).
    decision = _decision_for(allocation)
    artifact_path = _contained_artifact_path(
        artifact_dir, f"{attempt_id}{_ARTIFACT_SUFFIX}")
    expected_artifact = str(artifact_path)
    # HIGH 2026-10-10 (run isolation): the shared dispatches.jsonl is
    # written by every concurrent driver. Thread the envelope's per-run
    # binding into the dispatch record so records stay attributable per
    # run. Tier envelopes carry it as run_nonce (J-007; the driver sets
    # run_nonce=run_id); assignment envelopes carry run_id directly.
    env = envelope or {}
    record = disp.create_dispatch(
        decision, task_id=task_id, expected_artifact=expected_artifact,
        deadline_seconds=timeout,
        source=f"pipeline-worker/t{tier}",
        run_id=str(env.get("run_nonce") or env.get("run_id") or ""))
    dispatch_id = record.dispatch_id
    try:
        disp.mark_executing(dispatch_id)
    except Exception:
        pass  # fake clients may not implement the full lifecycle

    # ---- execute (fake adapters in tests; 0 provider calls) ----
    # A raising adapter is a failed attempt, never an escaped exception:
    # the supervised dispatch always closes via fail_dispatch + sealed
    # receipt, so a crashing worker cannot leave a zombie "executing".
    # BaseExceptions need explicit handling because `except Exception`
    # does not catch them:
    #   - SystemExit from a hostile adapter must not exit the driver
    #     process (sys.exit() with no code exits 0: silent success).
    #     Fail closed as a named failed attempt instead.
    #   - KeyboardInterrupt still aborts the run (operator intent), but
    #     only after the attempt is recorded failed and fail_dispatch
    #     runs, so the interrupt cannot leave a zombie "executing".
    # HIGH J-001-residual (wave6 re-attack 2026-10-10): the kill checks at
    # the dispatch loop top and at dispatch_plan entry leave a ~2.1s
    # window (envelope resolution, artifact path, dispatch ledger) with
    # no re-check -- a kill set in that window was ignored and the unit
    # ran to completion. Re-check immediately before adapter.execute():
    # the brake is honored at the last possible instant. The open
    # dispatch is failed closed first so no zombie "executing" survives,
    # then the driver's KillObserved abort path owns the run (the
    # deferred import avoids a module cycle: driver_dispatch imports
    # worker at its top).
    if _kill_observed():
        disp.fail_dispatch(dispatch_id, "kill_observed_pre_execute")
        try:
            from pipeline.driver_dispatch import (
                KillObserved as _KillObserved)
        except ImportError:
            from driver_dispatch import KillObserved as _KillObserved
        raise _KillObserved(
            "PIPELINE_KILL observed immediately before adapter.execute() "
            "(J-001 pre-execute re-check)")
    try:
        result = adapter.execute(envelope)
    except KeyboardInterrupt:
        fail("adapter_keyboard_interrupt: KeyboardInterrupt")
        raise
    except SystemExit as exc:
        return fail(f"adapter_system_exit: SystemExit code={exc.code!r}")
    except Exception as exc:
        return fail(f"adapter_exception: {type(exc).__name__}: {exc}")
    if not isinstance(result, dict):
        return fail(f"adapter_malformed: execute() returned "
                    f"{type(result).__name__}, not a mapping")
    elapsed = result.get("elapsed_seconds")
    if isinstance(elapsed, bool) or not isinstance(elapsed, (int, float)):
        return fail("adapter_malformed: elapsed_seconds must be a number")
    if elapsed < 0:
        return fail("adapter_malformed: elapsed_seconds must be >= 0")

    # ---- deterministic timeout (before sanitization: a late response is
    # ---- a timeout first, whatever it smuggled) ----
    if elapsed > timeout:
        return fail(
            f"timeout: elapsed {elapsed}s exceeded timeout_seconds={timeout}")

    # ---- response sanitization (fail-closed, named violations) ----
    try:
        sanitize_or_reject(result.get("response"))
    except WorkerResponseRejected as exc:
        return fail(f"response_rejected: {exc}", violations=exc.violations)

    artifact_text = result.get("artifact_text")
    if not isinstance(artifact_text, str) or not artifact_text:
        return fail("adapter_malformed: artifact_text must be a non-empty string")
    _check_i64("artifact_chars", len(artifact_text))
    if len(artifact_text) > MAX_ARTIFACT_CHARS:
        return fail(f"artifact too large: {len(artifact_text)} chars "
                    f"(rejected, not truncated)")
    # C6C-001: a hostile str can carry lone surrogates, which .encode()
    # rejects with a raw UnicodeEncodeError -- escaping run_unit with no
    # sealed receipt and no fail_dispatch. Encode once, fail closed.
    try:
        artifact_bytes = artifact_text.encode("utf-8")
    except UnicodeError as exc:
        return fail(f"adapter_malformed: artifact_text not UTF-8 encodable: {exc}")

    # MEDIUM J-022: flag instruction-shaped content on the sealed receipt.
    # The scan runs after the artifact is known-good UTF-8; flags are a
    # tripwire for downstream consumers, never a rejection.
    content_flags = scan_artifact_text(artifact_text)

    # MEDIUM J-018: true provider invocations, self-reported by the
    # adapter (composite adapters make N internal calls per execute()).
    # Absent means 1 (the real adapters never retry internally). Fail
    # closed on garbage: the budget must never count down or NaN.
    invocations = result.get("provider_invocations", 1)
    if isinstance(invocations, bool) or not isinstance(invocations, int) \
            or invocations < 1:
        return fail("adapter_malformed: provider_invocations must be a "
                    f"positive int, got {invocations!r}")

    # ---- artifact + envelope-sealed receipt -> completion ----
    # C6C-002: mkdir/write_bytes can raise OSError (unwritable dir,
    # ENOSPC, file-where-dir-expected): a failed attempt with a sealed
    # receipt, never a raw escape. The path was containment-checked above;
    # the try here covers only write-time filesystem failures.
    # C13-004: a hostile in-process actor can swap a FIFO/symlink/device
    # in at the checked path after the containment check (same class as
    # the driver-side C13-001). write_bytes() would block forever opening
    # a FIFO for writing, or follow a symlink out -- refuse non-regular
    # targets fast, as a named failed attempt, never a hang.
    artifact_path = Path(expected_artifact)
    if artifact_path.is_symlink() or (
            artifact_path.exists() and not artifact_path.is_file()):
        return fail("artifact_write_error: non-regular file at artifact "
                    "path (refusing to write through tamper)")
    try:
        artifact_path.parent.mkdir(parents=True, exist_ok=True)
        artifact_path.write_bytes(artifact_bytes)
    except OSError as exc:
        return fail(f"artifact_write_error: {type(exc).__name__}: {exc}")
    artifact_sha = hashlib.sha256(artifact_bytes).hexdigest()
    verification = {
        "envelope_id": envelope_id,
        "envelope_sha256": seal,
        "prompt_ref": {"prompt_id": pin_tuple[0], "version": pin_tuple[1],
                       "sha256": pin_tuple[2]},
        "violations": [],
    }
    try:
        dispatch_receipt = disp.complete_dispatch(
            dispatch_id, str(artifact_path), verification=verification)
    except RuntimeError as exc:
        # WAVE7 deadline/terminal: a past-deadline dispatch expired
        # terminally; the artifact exists but completion is refused.
        # Named failed attempt with sealed receipt, never a raw
        # escape and never a late "completed".
        return fail(f"dispatch_terminal_refused: {exc}")
    receipt = seal_receipt("completed", str(artifact_path), artifact_sha,
                           None, dispatch_receipt)
    receipt["provider_invocations"] = invocations
    return AttemptRecord(
        task_id=task_id, tier=tier, attempt=attempt_index,
        allocation_ref=str(allocation.get("unit_ref") or task_id),
        artifact_ref=str(artifact_path), check_result_ref=None,
        terminal_state="completed", receipt=receipt,
        provider_invocations=invocations)
