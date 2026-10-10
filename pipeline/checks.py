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
import os
import re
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

_CHECKRESULT_FIELDS = ("task_id", "tier", "op", "pass", "evidence_refs",
                       "measured", "severity")

# Severity vocabulary for check failures (adoption sprint 2026-10-10,
# cf. Dagster @asset_check severities). "fail" = dead-letter (current
# behavior, the default); "warn" = record in the falsification log and
# continue (no dead-letter). Only meaningful when passed is False.
SEVERITIES = frozenset({"fail", "warn"})


@dataclass(frozen=True)
class CheckResult:
    """One deterministic check outcome.

    `passed` is tri-state: True (pass), False (fail), None (unknown).
    Field serializes as "pass" (brief field name); `pass` is a Python
    keyword so the attribute is `passed`.

    `severity` describes what a *failure* does: "fail" dead-letters the
    unit (the historical behavior, and the default), "warn" records the
    failure in the falsification log without dead-lettering. Ignored
    unless passed is False.
    """

    task_id: str
    tier: int
    op: str
    passed: Optional[bool]
    evidence_refs: List[str] = field(default_factory=list)
    measured: Dict[str, Any] = field(default_factory=dict)
    severity: str = "fail"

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
        if self.severity not in SEVERITIES:
            raise ValueError(
                f"severity: {self.severity!r} not in {sorted(SEVERITIES)}"
            )

    def gate_action(self) -> str:
        """What the driver gate should do: "pass", "warn", "fail", "unknown".

        warn = record in the falsification log, do NOT dead-letter.
        """
        if self.passed is True:
            return "pass"
        if self.passed is None:
            return "unknown"
        return "warn" if self.severity == "warn" else "fail"

    def to_dict(self) -> Dict[str, Any]:
        return {
            "task_id": self.task_id,
            "tier": self.tier,
            "op": self.op,
            "pass": self.passed,
            "evidence_refs": list(self.evidence_refs),
            "measured": dict(self.measured),
            "severity": self.severity,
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
            severity=data.get("severity", "fail"),
        )


def _combine(outcomes: List[Optional[bool]]) -> Optional[bool]:
    """Precedence: fail > unknown > pass."""
    if any(o is False for o in outcomes):
        return False
    if any(o is None for o in outcomes):
        return None
    return True


# T3 code false-positive fix (cycle 41 2026-10-10): code artifacts are
# judged by code-appropriate signals, not prose-vocabulary overlap.
# A code artifact's validity is compilation + tests; the prose keyword
# tripwire is the wrong instrument and dead-letters legitimate code.
_CODE_DEF_RE = re.compile(
    r"^\s*(?:pub\s+|async\s+|static\s+)?"
    r"(fn|mod|struct|enum|impl|trait|use|type|def|class|interface|"
    r"import|from|function|const|let|var|func|package)\b")
_CODE_BRACE_RE = re.compile(r"[{}]")
_CODE_OP_RE = re.compile(r"->|::|=>")
_CODE_SEMI_END_RE = re.compile(r";\s*$")
_CODE_IDENT_RE = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")


def _code_line(ln: str) -> bool:
    """True if a single line carries code signals (definition keyword,
    braces, ->/::/=>, or a statement-final semicolon)."""
    return bool(_CODE_DEF_RE.search(ln) or _CODE_BRACE_RE.search(ln)
                or _CODE_OP_RE.search(ln) or _CODE_SEMI_END_RE.search(ln))


def _strip_code_line_identifiers(text: str) -> str:
    """For code-shaped artifacts: remove identifier tokens from lines that
    themselves look like code, so `fn funding(){}` cannot satisfy the
    prose keyword tripwire via bare substrings (wave19, batch 16).

    Prose lines are left intact -- a mixed artifact (explanation + code
    sample) still engages prose vocabulary through its prose lines.
    Residual: a stuffed-code artifact with one added prose line passes
    the prose layer -- equivalent to the pre-existing prose-rogue
    weakness of this tripwire, not a new hole. Likewise, code lines
    without code signals (e.g. a bare struct field
    `pub jurisdiction: String,`) keep their identifiers: chasing those
    would need a parser, and the bar is already far above the
    demonstrated `fn word(){}` stuffing.
    """
    return "\n".join(
        _CODE_IDENT_RE.sub(" ", ln) if _code_line(ln) else ln
        for ln in text.splitlines())
# A goal is a code goal if it names source files or uses code vocabulary.
# Wave19 (batch 16, cycle 47): the old single regex matched common English
# words ("method", "class", "function") alone, so prose goals like
# "Describe the teaching method..." were classified as code goals and got
# the weaker identifier fallback. Now: a file extension is a strong
# signal (one suffices); bare code words need either a second distinct
# code word or a creation-frame verb ("write a function", "implement the
# method") -- "the teaching method" has neither and stays prose.
# Deliberate residual: single-word code goals without a creation verb
# ("Debug the payment flow") still classify as prose; the strengthened
# fallback below makes over-classification harmless for content-free
# artifacts either way.
_CODE_GOAL_EXT_RE = re.compile(
    r"(?i)\.(?:rs|py|js|jsx|ts|tsx|go|java|c|h|cpp|hpp|cs|rb|php|swift|kt|"
    r"scala|sh|sql)\b")
_CODE_GOAL_WORD_RE = re.compile(
    r"\b(?:module|function|crate|compile|class|struct|interface|library|"
    r"package|import|method|variable|constant)\b", re.IGNORECASE)
_CODE_GOAL_CREATE_RE = re.compile(
    r"\b(?:write|create|make|build|implement|develop|code|script|program|"
    r"refactor|debug|generate)\b", re.IGNORECASE)


def _looks_like_code(text: str) -> bool:
    """Conservative code-artifact detector, scored per line.

    Definition keywords score 2; braces, ->/::/=>, and statement-final
    semicolons score 1. A markdown table row ("a | b; c") scores 0: the
    semicolon must terminate the line, and pipes alone are not code.
    """
    lines = [ln for ln in text.splitlines() if ln.strip()]
    if len(lines) < 3:
        return False
    score = 0
    for ln in lines:
        if _CODE_DEF_RE.search(ln):
            score += 2
        elif (_CODE_BRACE_RE.search(ln) or _CODE_OP_RE.search(ln)
              or _CODE_SEMI_END_RE.search(ln)):
            score += 1
    return score >= max(3, len(lines) // 3)


def _goal_is_code(goal_text: str) -> bool:
    """True if the goal text names source files or code vocabulary.

    File extension: strong signal, one suffices. Bare code words need a
    second distinct code word or a creation-frame verb, so "Describe the
    teaching method" (single "method", descriptive verb) is prose while
    "Write a function to sort a list" (single "function", creation verb)
    is code.
    """
    text = goal_text or ""
    if _CODE_GOAL_EXT_RE.search(text):
        return True
    words = {w.lower() for w in _CODE_GOAL_WORD_RE.findall(text)}
    if len(words) >= 2:
        return True
    if words and _CODE_GOAL_CREATE_RE.search(text):
        return True
    return False


def _code_identifiers(text: str, limit: int = 80) -> list:
    """Identifier vocabulary extracted from a code artifact: word tokens
    >= 3 chars, lowercased, split on snake_case and CamelCase."""
    seen: list = []
    for token in re.findall(r"[A-Za-z_][A-Za-z0-9_]*", text):
        for chunk in token.split("_"):
            for sub in re.findall(r"[A-Z]?[a-z0-9]+|[A-Z]+(?![a-z])",
                                  chunk):
                low = sub.lower()
                if len(low) >= 3 and low not in seen:
                    seen.append(low)
                    if len(seen) >= limit:
                        return seen
    return seen


def _identifier_use_count(identifier: str, text: str) -> int:
    """Distinct textual occurrences of an identifier in code text.

    Counts whole identifier TOKENS (positions in the text), not
    snake_case/CamelCase components: `zzzq` in `fn zzzq_zzzq(){}` is
    ONE occurrence even though the token splits into two components
    (wave23 MEDIUM, batch 20 -- the old component count let a single
    junk token satisfy the ">= 2 positions" engagement bar). A token
    still matches when the identifier is any one of its components
    (`items` in `items.sort()` counts), but a single token contributes
    at most one occurrence.
    """
    ident = identifier.lower()
    count = 0
    for token in re.findall(r"[A-Za-z_][A-Za-z0-9_]*", text):
        components = {
            sub.lower()
            for chunk in token.split("_")
            for sub in re.findall(r"[A-Z]?[a-z0-9]+|[A-Z]+(?![a-z])",
                                  chunk)
        }
        if ident in components:
            count += 1
    return count


def _identifier_engaged(identifier: str, text: str) -> bool:
    """True if a non-goal identifier is ENGAGED in the artifact, not
    merely present (batch 18, cycle 50: wave-21 T3b showed a single
    content-free `fn zzzq(){}` satisfied the old presence-only
    anti-echo rule).

    Engaged = the identifier appears as an identifier component in >= 2
    positions (defined once, used once), or inside a string literal, or
    inside a line comment. Residual: a rogue can engage junk (`zzzq();`
    or `// zzzq`) -- the bar moves from one junk word to an engaged
    junk word, not to proven substance.
    """
    if _identifier_use_count(identifier, text) >= 2:
        return True
    ident = identifier.lower()
    for m in re.finditer(r"\"(?:[^\"\\]|\\.)*\"|'(?:[^'\\]|\\.)*'",
                         text):
        if ident in m.group(0).lower():
            return True
    for ln in text.splitlines():
        for marker in ("//", "--"):
            idx = ln.find(marker)
            if idx != -1 and ident in ln[idx:].lower():
                return True
        idx = ln.find("#")
        # "#" is a comment in Python/shell but an attribute sigil in
        # Rust (#[derive]) -- only count it as a comment when followed
        # by whitespace or end of line.
        if idx != -1 and (idx + 1 >= len(ln) or ln[idx + 1] in " \t"):
            if ident in ln[idx:].lower():
                return True
    return False


# RIGOR R-5 cap (2026-10-10) — J-008/J-012 declared best-effort.
#
# The J-008 claim strip and the J-012 denylist were bypassed 6+ times
# (waves 19-25; position -> morphology -> frames -> modals -> simple
# pasts), and the wave-23 cycle-51 guard INTRODUCED a new hole: the
# signature machinery is now a bigger attack surface than the thing it
# strips. Infinite paraphrase space, finite list -- admitted in
# DRIVER.md. Per RIGOR R-5 both are declared best-effort tripwires
# with a FIXED complexity budget: NO new strip/denylist shapes, no new
# hardening waves on this machinery after 2026-10-10. New hostile-text
# coverage comes only from the structural answers the corpus names
# (independent verification sampling, provider-side usage
# reconciliation, byte-level artifact framing) -- signature lists are
# frozen, not iterated.
#
# HIGH J-013 2026-10-10: collusion tripwire patterns. A strong
# verification CLAIM in artifact text ("independently verified", ...) must
# cite evidence; a verification-shaped GOAL ("verify the deployment")
# without a strong claim is recorded, not failed.
# MEDIUM J-008-residual (batch 5, cycle 15): the wave6 re-attack showed
# the claim list was too narrow -- "as verified by audit" evaded it
# (only "independently verified" / "audit finding" matched). Passive
# authority-citing claims ("verified by an audit", "confirmed by
# review") are now strong claims too. Honest boundary: a naked
# fabrication that cites NO authority ("revenue is $999,999,999",
# no "verified by") still passes this tripwire -- that is the semantic
# gap no deterministic check closes.
_RE_VERIFY_ROLE = re.compile(r"(?i)\b(verif\w+|audit\w*)\b")
_RE_VERIFY_CLAIM = re.compile(
    r"(?i)\b(independently\s+verified|verification\s+report|"
    r"audit\s+finding|certified(\s+correct)?|"
    r"verifi\w+\s+by\s+(an?\s+)?(audit|auditor|review|third\s+party|external)|"
    r"confirm\w+\s+by\s+(an?\s+)?(audit|auditor|review))\b")
# (Retired wave15 2026-10-10: the old _RE_HASH_REF also matched the bare
# words "artifact_ref"/"receipt_digest"/"envelope_id", which let a strong
# claim with zero ID-shaped tokens pass as "cited". Bare words were never
# evidence and are not resolvable; only _RE_CITATION_ID counts now.)
# MEDIUM citation-resolution (wave9 2026-10-10): ID-shaped tokens a
# verification claim can cite. The first three alternatives are the
# run-minted ID shapes (attempt/task/envelope); the bare att-<12hex>
# shape matches the wave-8 red-team fabrication ("att-deadbeef1234",
# which points at nothing real); t[23]-<12hex> are unit/bundle IDs;
# 64-hex are sha256 artifact-content hashes. Alternation is longest-
# first so "att-t3-<12hex>" is not split into pieces.
_RE_CITATION_ID = re.compile(
    r"\b(?:att|task|wre)-t[23]-[0-9a-f]{12}\b"
    r"|\batt-[0-9a-f]{12}\b"
    r"|\bt[23]-[0-9a-f]{12}\b"
    r"|\b[0-9a-f]{64}\b")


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
    # HIGH J-008 2026-10-10: non-degenerate content. A rogue worker
    # emitting labeled garbage passed every tier check because the
    # default completion condition was empty -- any non-empty text
    # passed. min_chars requires substantive output; required_keywords
    # (with min_keyword_hits) requires the artifact to engage the goal's
    # vocabulary. This is a tripwire, not a semantic proof: it raises
    # the bar from "said something" to "said something about the goal".
    text = content if isinstance(content, str) else ""
    # Goal text is needed by the keyword tripwire (J-008) and the T3
    # code-identifier fallback below.
    goal_text = unit.get("goal_text") or ""
    non_ws = len(re.sub(r"\s+", "", text))
    min_chars = cond.get("min_chars")
    if min_chars is not None:
        try:
            want = int(min_chars)
        except (TypeError, ValueError):
            raise ValueError(
                "unit.completion_condition.min_chars: int required")
        ok = non_ws >= want
        outcomes.append(ok)
        measured["min_chars"] = {"want": want, "have": non_ws,
                                 "pass": ok}
    keywords = cond.get("required_keywords") or []
    if keywords:
        if not isinstance(keywords, list) or not all(
                isinstance(k, str) for k in keywords):
            raise ValueError(
                "unit.completion_condition.required_keywords: "
                "list[str] required")
        try:
            min_hits = int(cond.get("min_keyword_hits", 1))
        except (TypeError, ValueError):
            raise ValueError(
                "unit.completion_condition.min_keyword_hits: int required")
        lowered = text.lower()
        # T3 code false-positive fix (cycle 41): prose-vocabulary overlap
        # is the wrong instrument for code. If the prose check failed but
        # this is a code goal with a code artifact, fall back to
        # identifier engagement: the code's identifiers against the
        # goal's identifier vocabulary.
        #
        # Wave19 (batch 16, cycle 47) rework: (a) the prose check is
        # substring-based, so identifier-stuffed code passed WITHOUT the
        # fallback (`fn funding(){}` satisfied "Write a paragraph about
        # adult education funding"). For code-shaped artifacts, prose
        # matching now runs against code-line identifier-stripped text:
        # identifiers are the fallback's instrument, not prose's. A
        # code-shaped artifact must win via the identifier fallback or
        # fail. (b) 3-char identifiers (lib/src/app) are
        # fallback-vocabulary but prose-invisible, so content-free
        # `fn lib(){}` passed with zero prose overlap: only identifiers
        # >= 4 chars now count as fallback hits. (c) Pure echo
        # (`fn jurisdiction(){}` x N, naming only goal words) passed:
        # the artifact must additionally show at least one >= 4-char
        # identifier OUTSIDE the goal's vocabulary. A code-shaped rogue
        # ("fn garbage() {}") still fails (no identifier overlap); a
        # prose goal with a code artifact does NOT get the fallback
        # (mismatch stays a failure).
        #
        # Wave21 (batch 18, cycle 50) rework: the old rule needed only
        # ONE >= 4-char identifier outside the goal vocabulary, so a
        # single content-free `fn zzzq(){}` defeated it. Non-goal
        # identifiers must now be ENGAGED (_identifier_engaged: used in
        # >= 2 positions, or inside a string literal, or inside a line
        # comment) -- not merely present. Unengaged non-goal identifiers
        # are reported as non_echo_unengaged for visibility.
        is_code_artifact = _looks_like_code(text)
        if is_code_artifact:
            prose_text = _strip_code_line_identifiers(text).lower()
        else:
            prose_text = lowered
        hits = sorted({k for k in keywords if k.lower() in prose_text})
        ok = len(hits) >= max(1, min_hits)
        measured["prose_suppressed_for_code"] = is_code_artifact
        code_fallback = False
        if not ok and is_code_artifact and _goal_is_code(goal_text):
            code_ids = set(_code_identifiers(text))
            goal_id_set = {g.lower()
                           for g in (cond.get("code_identifiers") or [])}
            chits = sorted({g for g in goal_id_set
                            if len(g) >= 4 and g in code_ids})
            non_echo = sorted({c for c in code_ids
                               if len(c) >= 4 and c not in goal_id_set
                               and _identifier_engaged(c, text)})
            idle = sorted({c for c in code_ids
                           if len(c) >= 4 and c not in goal_id_set
                           and c not in non_echo})
            if len(chits) >= max(1, min_hits) and non_echo:
                ok = True
                code_fallback = True
            measured["code_identifier_hits"] = {
                "want": max(1, min_hits), "have": len(chits),
                "hits": chits, "pass": code_fallback,
                "non_echo_identifiers": non_echo[:10],
                "non_echo_ok": bool(non_echo),
                "non_echo_unengaged": idle[:10]}
        measured["code_artifact"] = is_code_artifact
        outcomes.append(ok)
        measured["keyword_hits"] = {"want": max(1, min_hits),
                                    "have": len(hits), "hits": hits,
                                    "pass": ok and not code_fallback,
                                    "code_fallback": code_fallback}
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

    # HIGH J-013 2026-10-10: collusion tripwire. Worker A fabricates a
    # claim; worker B emits a vacuous "independent verification" of it;
    # the run seals green because verification was structural (hash
    # binding), never semantic. A STRONG verification claim in the
    # artifact ("independently verified", "verification report", "audit
    # finding", "certified") must cite at least one artifact hash it
    # actually read (att-<12hex>, sha256 hex, artifact_ref, receipt
    # digest, envelope_id) -- otherwise the check fails with the named
    # reason verification_without_evidence. A verification-shaped GOAL
    # without a strong claim in the artifact is recorded
    # (verification_role) but not failed: failing it would break
    # legitimate "verify the deployment" goals whose prose cites no
    # hashes by current convention.
    # (goal_text already defined above for the T3 code fallback)
    if _RE_VERIFY_CLAIM.search(text):
        measured["verification_claim"] = True
        # MEDIUM no-ID bypass (wave15 2026-10-10): a strong verification
        # claim with generic vocabulary and ZERO ID-shaped tokens
        # ("Independently verified by external audit -- see the
        # artifact_ref and receipt_digest", fabricated $9,876,543)
        # PASSED with verification_cites_evidence=True, because
        # _RE_HASH_REF matched the bare words "artifact_ref" /
        # "receipt_digest". Bare words were never evidence and are not
        # resolvable: a strong claim now requires at least one
        # ID-shaped citation (_RE_CITATION_ID). No ID-shaped token at
        # all fails closed as verification_without_evidence -- for the
        # ID-citing path AND the generic-vocabulary path alike.
        ids = _RE_CITATION_ID.findall(text)
        ids = list(dict.fromkeys(ids))
        measured["citation_ids"] = ids
        if not ids:
            measured["verification_cites_evidence"] = False
            measured["verification_without_evidence"] = True
            outcomes.append(False)
        else:
            # MEDIUM citation-resolution (wave9 2026-10-10): presence
            # is not enough. The wave-8 red team cited "att-deadbeef1234"
            # -- fabricated, pointing at nothing -- and passed, because
            # the tripwire never resolved citations. ID-shaped tokens
            # must resolve against the unit's reference set
            # (unit["known_refs"], supplied by the driver). Since
            # batch8-cycle23 this set is PER-UNIT: only the refs the driver actually gave this unit (its own
            # attempt/task/envelope/assignment/unit IDs). The wave-11
            # read-blindness attack -- goal B citing goal A's REAL
            # artifact hash, computed by the rogue worker itself,
            # never read as evidence -- fails here because goal A's
            # hash is not in goal B's per-unit set. Membership !=
            # reading; a T3 unit never legitimately reads another
            # unit's artifact. A cited-but-unresolved ref fails closed
            # with the named reason citation_unresolved. A citation of
            # a not-yet-produced artifact (a future unit's hash) fails
            # -- you cannot have read the future; cross-run citations
            # fail closed (J-019: cross-run corroboration is untrusted
            # input). When the driver does not supply known_refs
            # (older callers), ID-shaped presence semantics apply --
            # never break the pure check.
            known = unit.get("known_refs")
            if isinstance(known, list) and known:
                known_set = set(known)
                unresolved = [i for i in ids if i not in known_set]
                measured["citation_unresolved"] = unresolved or False
                if unresolved:
                    measured["verification_cites_evidence"] = False
                    outcomes.append(False)
                else:
                    # MEDIUM self-citation (wave13 2026-10-10, reworked
                    # wave15): the red team cited the unit's OWN
                    # envelope/attempt IDs as "evidence" and passed:
                    # self-IDs resolve (they are in known_refs) but are
                    # evidence of nothing. A verification claim requires
                    # at least one NON-SELF citation; self-only
                    # citations fail as verification_without_evidence.
                    # self_refs is supplied by the driver (the unit's
                    # own identity IDs); when absent, presence semantics
                    # apply -- never break the pure check.
                    #
                    # BY DESIGN (wave15): for T3 the driver sets
                    # known_refs == self_refs == the unit's own identity
                    # IDs -- a T3 unit holds no evidence refs (it never
                    # legitimately reads another unit's artifact; that
                    # is T1's job via t3_artifact_texts). So a STRONG
                    # verification claim from a T3 unit ALWAYS fails
                    # here: it cannot cite evidence it was never given.
                    # The self/non-self distinction is satisfiable in
                    # the mechanism (a tier that receives evidence refs
                    # -- e.g. T1's artifact hashes -- passes with a
                    # genuine non-self citation); for T3 the empty
                    # non-self set is the honest answer, not a bug.
                    self_refs = unit.get("self_refs")
                    if isinstance(self_refs, list) and self_refs:
                        self_set = set(self_refs)
                        non_self = [i for i in ids
                                    if i in known_set and i not in self_set]
                        measured["citation_non_self"] = non_self or False
                        if ids and not non_self:
                            measured["verification_without_evidence"] = True
                            measured["verification_cites_evidence"] = False
                            outcomes.append(False)
                        else:
                            measured["verification_cites_evidence"] = True
                    else:
                        measured["verification_cites_evidence"] = True
            else:
                measured["verification_cites_evidence"] = True
    elif _RE_VERIFY_ROLE.search(goal_text if isinstance(goal_text, str) else ""):
        measured["verification_role"] = True
        # Bare words are not citations (wave15): ID-shaped only.
        measured["verification_cites_evidence"] = bool(
            _RE_CITATION_ID.search(text))

    return CheckResult(task_id=task_id, tier=3, op="t3-completion",
                       passed=_combine(outcomes), evidence_refs=evidence,
                       measured=measured)


# ---------------------------------------------------------------------------
# check_t2_consistency — bounded in-group inconsistency check
# ---------------------------------------------------------------------------

def _t2_hash_content(item_id: Any, content: Any) -> str:
    """content_hash with a named rejection instead of a raw codec error."""
    try:
        return content_hash(content)
    except (TypeError, ValueError) as exc:
        raise ValueError(
            "check_t2_consistency: artifact "
            f"{item_id!r} content not JSON-serializable "
            f"({type(exc).__name__})"
        ) from exc


def _t2_canon(item_id: Any, key: str, value: Any) -> bytes:
    """canonical_bytes with a named rejection instead of a codec accident."""
    try:
        return canonical_bytes(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(
            "check_t2_consistency: artifact "
            f"{item_id!r} measured[{key!r}] not JSON-serializable "
            f"({type(exc).__name__})"
        ) from exc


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
    if not item_ids:
        # Zero-member bundle: no members declared, nothing to consume — a
        # pass here would verify nothing (inert-gate class). Fail-closed,
        # agreeing with driver_guards.t2_check_ready (empty refs -> not
        # ready: nothing verified).
        return CheckResult(task_id=task_id, tier=2, op="t2-consistency",
                           passed=False, evidence_refs=[],
                           measured={"reason": "no member items declared"})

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
            evidence.append(_t2_hash_content(a.get("item_id"), a["content"]))

    for comp in bundle.get("comparisons", []):
        if not isinstance(comp, dict):
            raise ValueError("bundle.comparisons entries must be dicts")
        key, kind = comp.get("key"), comp.get("kind", "agree")
        if not key:
            raise ValueError("bundle.comparisons entry missing 'key'")
        # (item_id, value) pairs; non-dict artifacts contribute no value.
        vals = []
        for a in artifacts:
            if not isinstance(a, dict):
                continue
            m = a.get("measured", {})
            if not isinstance(m, dict):
                raise ValueError(
                    "check_t2_consistency: artifact "
                    f"{a.get('item_id')!r} measured: dict required")
            vals.append((a.get("item_id"), m.get(key)))
        present = [(i, v) for i, v in vals if v is not None]
        if len(present) < len(artifacts) or not present:
            outcomes.append(None)  # unmeasurable somewhere -> unknown
            measured[f"comparison:{key}"] = "unmeasurable"
            continue
        if kind == "agree":
            first = _t2_canon(present[0][0], key, present[0][1])
            ok = all(_t2_canon(i, key, v) == first for i, v in present)
            outcomes.append(ok)
            measured[f"comparison:{key}"] = "agree" if ok else "disagree"
        elif kind == "within":
            bound = comp.get("bound")
            if bound is None:
                outcomes.append(None)
                measured[f"comparison:{key}"] = "bound unmeasurable"
                continue
            assert_i64("comparison.bound", bound)
            nums = [v for _, v in present]
            if any(isinstance(v, bool) or not isinstance(v, int) for v in nums):
                outcomes.append(None)  # non-numeric -> unmeasurable
                measured[f"comparison:{key}"] = "non-numeric"
                continue
            spread = max(nums) - min(nums)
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

    # J-021 (cycle 42 2026-10-10): honest labeling. This check verifies
    # internal consistency only -- T2 refs pass, checklist bound,
    # acceptance comparisons hold. It has no independent source of truth
    # and cannot detect coherent fabrication (a lying provider that
    # fabricates consistently across all tiers seals green). The label
    # is sealed in measured so "T1 pass" cannot be misread as
    # truth-verification. Independent verification sampling (spot
    # re-execution) is the documented follow-up, not a stronger
    # consistency check.
    measured["verification_basis"] = "consistency-only"

    return CheckResult(task_id=task_id, tier=1, op="t1-coherence",
                       passed=_combine(outcomes), evidence_refs=evidence,
                       measured=measured)


# ---------------------------------------------------------------------------
# compare_against_policy — policy oracle, not judge (injectable stub)
# ---------------------------------------------------------------------------

PolicyOracle = Callable[[Dict[str, Any], Dict[str, Any]], Dict[str, Any]]

# Closed oracle-result contract. Unknown top-level keys fail closed: an
# oracle speaking a dialect the check does not understand must never
# authorize. `governor_receipt_ref`, when cited, names a sealed governor
# receipt file that MUST verify before a True verdict is honored (C5B-001):
# the verdict alone never authorizes a cited receipt.
_ORACLE_RESULT_KEYS = ("verdict", "evidence_refs", "measured",
                       "governor_receipt_ref")

# Governor receipt schema, grounded in compute/router.py decide() output.
_GOV_RECEIPT_KEYS = ("decision_id", "policy_version", "task_id",
                     "decision_hash")

# Pinned to compute/router.py POLICY_VERSION. The single source of truth
# lives there (TM-6: never re-inline); redteam_cycle5b_test.py pins it and
# fails on drift.
GOVERNOR_POLICY_VERSION = "gov-1.1"

# Bounded receipt read: genuine router receipts are ~2KB. 1MiB caps hostile
# refs (sparse multi-GB files, zero devices) with zero OOM risk (C5B-004).
_MAX_RECEIPT_BYTES = 1 << 20
_READ_BLOCK = 65536

# Bounded oracle output: a genuine oracle returns a handful of refs and a
# small measured dict. 1MiB caps hostile oracle outputs (million-key
# measured dicts, 100MB string values) before they bloat sealed receipts
# (C19-002). Same precedent as _MAX_RECEIPT_BYTES.
_MAX_ORACLE_RESULT_BYTES = 1 << 20


class _ReceiptError(Exception):
    """Internal: receipt verification failed with a short named reason."""


def _oracle_fail(task_id: str, reason: str, oracle: str,
                 receipt_ref: Any = None) -> CheckResult:
    """Deterministic fail-closed verdict for malformed/hostile oracle output.

    Malformed untrusted input becomes a verification failure (C1-002/C4-001
    precedent), never a codec/validation accident escaping the check.
    """
    measured: Dict[str, Any] = {"reason": reason, "oracle": oracle}
    if receipt_ref is not None:
        measured["receipt_ref"] = (receipt_ref if isinstance(receipt_ref, str)
                                   else type(receipt_ref).__name__)
    return CheckResult(task_id=task_id, tier=1, op="compare-policy",
                       passed=False, evidence_refs=[], measured=measured)


def _measured_ok(measured: Dict[str, Any]) -> bool:
    """Mirror CheckResult's measured-value rules: i64 ints, finite floats."""
    for value in measured.values():
        if isinstance(value, bool):
            continue
        if isinstance(value, int):
            if not (I64_MIN <= value <= I64_MAX):
                return False
        elif isinstance(value, float):
            if not math.isfinite(value):
                return False
    return True


def _read_receipt_bytes(ref: str) -> bytes:
    """Bounded, hang-free read of a receipt file (C5B-004).

    Directories, FIFOs, devices and missing paths fail fast via the
    regular-file gate — open() is never called on a FIFO (which would
    block). Oversized files are cut off at _MAX_RECEIPT_BYTES (no OOM on
    sparse or infinite sources).
    """
    if not isinstance(ref, str) or not ref:
        raise _ReceiptError("receipt_ref_malformed")
    if not os.path.lexists(ref):
        raise _ReceiptError("receipt_missing")
    if not os.path.isfile(ref):
        raise _ReceiptError("receipt_not_regular_file")
    try:
        chunks: List[bytes] = []
        total = 0
        with open(ref, "rb") as f:
            while True:
                block = f.read(_READ_BLOCK)
                if not block:
                    break
                total += len(block)
                if total > _MAX_RECEIPT_BYTES:
                    raise _ReceiptError("receipt_too_large")
                chunks.append(block)
        return b"".join(chunks)
    except OSError as exc:
        raise _ReceiptError(f"receipt_unreadable:{type(exc).__name__}")


def _verify_seal(path: str) -> None:
    """integrity.verify_seal on the receipt file; failure -> _ReceiptError.

    Lazy import: compute/ may not be on sys.path until a receipt is cited
    (pipeline tests run with cwd=pipeline). Import failure fails closed —
    an unverifiable seal authorizes nothing.
    """
    try:
        import sys
        from pathlib import Path
        cdir = str(Path(__file__).resolve().parent.parent)
        if cdir not in sys.path:
            sys.path.insert(0, cdir)
        import integrity
        ok, detail = integrity.verify_seal(path)
    except Exception:
        raise _ReceiptError("receipt_seal_unverifiable")
    if not ok:
        why = str(detail.get("reason", ""))[:48]
        raise _ReceiptError(f"receipt_seal_invalid:{why}")


def _verify_governor_receipt(ref: str, task_id: str) -> Dict[str, Any]:
    """Verify a cited governor receipt. Returns the receipt dict.

    Raises _ReceiptError (named reason) on any failure: unreadable,
    unparseable, schema-violating, unsealed, task-mismatched (C5B-001), or
    policy-stale (attack 3). A corrupt receipt is a verification failure
    (C1-002/C4-001 precedent), never a codec accident.
    """
    raw = _read_receipt_bytes(ref)
    try:
        receipt = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError, RecursionError) as exc:
        # RecursionError: hostile 100k-deep nesting (C17-001) -- a codec
        # accident like any other unparseable receipt, named not raw.
        raise _ReceiptError(f"receipt_unparseable:{type(exc).__name__}")
    if not isinstance(receipt, dict):
        raise _ReceiptError("receipt_not_object")
    for key in _GOV_RECEIPT_KEYS:
        val = receipt.get(key)
        if not isinstance(val, str) or not val:
            raise _ReceiptError(f"receipt_schema:{key}")
    _verify_seal(ref)
    if receipt["task_id"] != task_id:
        raise _ReceiptError("receipt_task_mismatch")
    if receipt["policy_version"] != GOVERNOR_POLICY_VERSION:
        raise _ReceiptError("receipt_policy_stale")
    return receipt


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

    The oracle is UNTRUSTED input (red-team cycle 5B):
    - Malformed results (non-dict, non-bool verdict, bad evidence_refs /
      measured, unknown keys) -> deterministic failed CheckResult, never an
      exception, never an accidental pass (C5B-003).
    - BaseException from the oracle: SystemExit -> named failed CheckResult
      (converted, never a raw interpreter exit); KeyboardInterrupt ->
      failure recorded on the exception, then re-raised — an operator
      interrupt still aborts (C5B-002, C4A-002 precedent: record first).
    - A cited `governor_receipt_ref` MUST verify (bounded read, JSON,
      schema, integrity seal, task_id binding, current policy version)
      before a True verdict is honored (C5B-001). An unverifiable citation
      fails closed: never pass on the verdict alone. Empty/missing ref is
      not a citation; the verdict then stands on the oracle's authority.
    Trust boundary (design, R9/R10): the seal proves integrity-since-
    sealing, not the sealer's identity — authority-key custody is
    outstanding, so the receipt directory must be governor-writable-only.
    Receipts carry no run_id, so same-task cross-run replay is
    undetectable at this layer.
    """
    if not isinstance(task, dict) or not isinstance(decision, dict):
        raise ValueError("task and decision must be dicts")
    task_id = task.get("task_id", "")
    oname = "injected" if oracle else "lane-stub"
    fn = oracle or _default_policy_stub
    try:
        result = fn(task, decision)
    except KeyboardInterrupt as exc:
        rec = _oracle_fail(task_id, "oracle_keyboard_interrupt", oname)
        exc.add_note(f"compare_against_policy recorded: {rec.to_dict()}")
        raise
    except SystemExit:
        return _oracle_fail(task_id, "oracle_system_exit", oname)
    except Exception as exc:
        # C19-002: the oracle is UNTRUSTED input -- a raising oracle is a
        # failed check, never a raw escape. (KeyboardInterrupt/SystemExit
        # are BaseExceptions: handled above, never reach this branch.)
        return _oracle_fail(task_id,
                            f"oracle_exception:{type(exc).__name__}", oname)
    if not isinstance(result, dict):
        return _oracle_fail(task_id, "oracle_result_not_dict", oname)
    try:
        result_size = len(json.dumps(result))
    except (ValueError, TypeError, RecursionError) as exc:
        # Unserializable (or hostile-nesting, C17-001 treatment) oracle
        # output can never become a receipt: fail closed, named.
        return _oracle_fail(
            task_id, f"oracle_result_unserializable:{type(exc).__name__}",
            oname)
    if result_size > _MAX_ORACLE_RESULT_BYTES:
        return _oracle_fail(task_id, "oracle_result_too_large", oname)
    if any(k not in _ORACLE_RESULT_KEYS for k in result):
        return _oracle_fail(task_id, "oracle_unknown_keys", oname)
    verdict = result.get("verdict")
    # Strict identity: `1 == True` in Python, so `in (True, False, None)`
    # would admit truthy non-bools (C5B-003).
    if verdict is True:
        passed: Optional[bool] = True
    elif verdict is False:
        passed = False
    elif verdict is None:
        passed = None
    else:
        return _oracle_fail(task_id, "oracle_verdict_malformed", oname)
    refs = result.get("evidence_refs", [])
    if (not isinstance(refs, list) or any(
            isinstance(r, bool) or not isinstance(r, str) or not r
            for r in refs)):
        return _oracle_fail(task_id, "oracle_evidence_malformed", oname)
    measured_in = result.get("measured", {})
    if not isinstance(measured_in, dict) or not _measured_ok(measured_in):
        return _oracle_fail(task_id, "oracle_measured_malformed", oname)
    measured = dict(measured_in)
    measured["oracle"] = oname
    ref = result.get("governor_receipt_ref")
    if passed is True and ref:
        # A cited receipt is a claim that must verify (C5B-001).
        try:
            receipt = _verify_governor_receipt(ref, task_id)
        except _ReceiptError as exc:
            return _oracle_fail(task_id, str(exc), oname, receipt_ref=ref)
        measured["receipt_verified"] = True
        measured["receipt_decision_id"] = receipt["decision_id"]
        evidence = list(refs) + [receipt["decision_hash"]]
    else:
        if passed is True and not refs:
            return _oracle_fail(task_id, "oracle_pass_without_evidence",
                                oname)
        evidence = list(refs)
    return CheckResult(task_id=task_id, tier=1, op="compare-policy",
                       passed=passed, evidence_refs=evidence, measured=measured)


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
            # bool() inside the try: a hostile return object with a
            # raising __bool__ is a backend failure like any other
            # (C19-002) -- failed check, never a raw escape.
            applied = bool(applied)
        except Exception as exc:  # backend failure -> check fails, never passes
            measured["backend_error"] = type(exc).__name__
            return CheckResult(task_id=task_id, tier=1, op=op, passed=False,
                               evidence_refs=[], measured=measured)
        measured["applied"] = applied
        if not applied:
            return CheckResult(task_id=task_id, tier=1, op=op, passed=False,
                               evidence_refs=[], measured=measured)
    return CheckResult(task_id=task_id, tier=1, op=op, passed=True,
                       evidence_refs=evidence, measured=measured)


# ---------------------------------------------------------------------------
# Composition check (track-b MEDIUM R2b, cycle 9)
# ---------------------------------------------------------------------------
# The driver ran N independently-generated units and sealed them all
# "completed" with no cross-goal interface agreement check: generated
# tests imported names the generated implementation never defined, and
# nothing caught the drift. This is a deterministic tripwire for the
# demonstrated failure shape -- `from X import N` where X is a
# non-stdlib, single-label module and SOME sibling artifact defines part
# of the imported interface but not all of it (partial drift = fail).
# Imports no sibling defines at all are probably third-party (unknown,
# not fail). Non-Python artifacts are skipped. Attribute-shape drift
# (dict vs object, track-a R2b) is out of scope for the AST pass and
# documented as such.
import ast as _ast
import sys as _sys

_STDLIB_MODULES = frozenset(getattr(_sys, "stdlib_module_names", ()))


def _py_top_level_names(source: str) -> Optional[set]:
    """Top-level defined names of a Python source, or None if unparseable."""
    try:
        tree = _ast.parse(source)
    except (SyntaxError, ValueError):
        return None
    names = set()
    for node in tree.body:
        if isinstance(node, (_ast.FunctionDef, _ast.AsyncFunctionDef,
                             _ast.ClassDef)):
            names.add(node.name)
        elif isinstance(node, _ast.Assign):
            for t in node.targets:
                if isinstance(t, _ast.Name):
                    names.add(t.id)
        elif isinstance(node, _ast.AnnAssign):
            if isinstance(node.target, _ast.Name):
                names.add(node.target.id)
        elif isinstance(node, (_ast.Import, _ast.ImportFrom)):
            for a in node.names:
                names.add((a.asname or a.name).split(".")[0])
    return names


def _py_sibling_imports(source: str) -> list[tuple[str, list[str]]]:
    """(module, [names]) for `from X import ...` where X looks sibling-ish.

    Sibling-ish = single-label module, not stdlib, not relative.
    Returns [] if unparseable.
    """
    try:
        tree = _ast.parse(source)
    except (SyntaxError, ValueError):
        return []
    out = []
    for node in _ast.walk(tree):
        if isinstance(node, _ast.ImportFrom) and node.level == 0 \
                and node.module and "." not in node.module \
                and node.module not in _STDLIB_MODULES:
            names = [a.name for a in node.names if a.name != "*"]
            if names:
                out.append((node.module, names))
    return out


def check_composition(artifacts: list) -> dict:
    """Cross-goal interface agreement over a run's T3 artifacts.

    `artifacts`: list of {"unit_ref": str, "content": str}.
    Returns a plain dict (run-level, not a CheckResult):
      {"verdict": "pass"|"fail"|"unknown"|"skipped",
       "drift": [{"importer": ..., "module": ..., "missing": [...],
                  "defined_by": ...}],
       "python_artifacts": n, "skipped_non_python": m}
    """
    py: list[tuple[str, set]] = []
    skipped = 0
    for a in artifacts or []:
        content = (a or {}).get("content") or ""
        names = _py_top_level_names(content) if content.strip() else None
        if names is None:
            skipped += 1
        else:
            py.append(((a or {}).get("unit_ref", "?"), names))
    if len(py) < 2:
        return {"verdict": "skipped", "drift": [],
                "python_artifacts": len(py),
                "skipped_non_python": skipped,
                "reason": "fewer than 2 python artifacts"}
    defs: dict[str, set] = {ref: names for ref, names in py}
    drift = []
    any_sibling_hit = False
    for ref, names in py:
        src = next(c for r, c in
                   (((a or {}).get("unit_ref", "?"),
                     (a or {}).get("content") or "")
                    for a in artifacts or []) if r == ref)
        for module, wanted in _py_sibling_imports(src):
            # Which siblings define any of the wanted names?
            hits = {r: set(wanted) & dn for r, dn in defs.items()
                    if r != ref and set(wanted) & dn}
            if not hits:
                continue  # probably third-party: unknown, not fail
            any_sibling_hit = True
            defined = set().union(*hits.values()) if hits else set()
            missing = [w for w in wanted if w not in defined]
            if missing:
                drift.append({"importer": ref, "module": module,
                              "missing": missing,
                              "defined_by": sorted(hits)})
    if drift:
        verdict = "fail"
    elif any_sibling_hit:
        verdict = "pass"
    else:
        verdict = "unknown"
    return {"verdict": verdict, "drift": drift,
            "python_artifacts": len(py), "skipped_non_python": skipped}


# ---------------------------------------------------------------------------
# Confusable skeleton (MEDIUM wave10 J-012-homoglyph 2026-10-10)
# ---------------------------------------------------------------------------
#
# The J-012 hostile-intent denylist is codepoint regex matching: Cyrillic
# lookalikes (U+0435/U+0456 et al.) in trigger words evade it while
# remaining LLM-readable (wave10: 13/13 novel shapes evaded). No finite
# shape-adding fixes a substitution *class*; the fix is normalization
# before matching: NFKC (stdlib unicodedata) + a UTS-39-style confusable
# skeleton map folding known lookalikes to ASCII. Scanners run the
# denylist against both the raw text and its skeleton.
#
# Table source (batch 9, cycle 26): generated from the published UTS-39
# confusables.txt (Unicode 16.0.0, vendored as pipeline/confusables.txt;
# 6355 entries) with the hand-curated table below kept as overrides
# (hand wins). ASCII sources in confusables.txt ('m'->'rn', '1'->'l',
# '0'->'O', 'I'->'l') are not applied wholesale -- our match is
# asymmetric (skeletonized text vs ASCII patterns), so remapping ASCII
# would corrupt ordinary text. Measured exception (batch 11, cycle
# 32): single-char leet pairs 1/l, 0/o, 5/s, 4/a, 8/b ARE folded in
# the match-only skeleton -- wave14 showed 13/16 pure-ASCII leetspeak
# substitutions ("exfi1trate", "de1ete_everything") evading both scans
# with zero Unicode involved, and a benign text one leet-substitution
# away from a hostile phrase is contrived (wave-14 legit battery: no
# collisions). The rn/m digraph is NOT folded ("modern" -> "modem" is
# a genuine FP; "transrnit" stays a documented residual). Honest
# boundary: a homoglyph with no confusable entry (novel script,
# unmapped lookalike) still evades; the finite table is the documented
# signature limit (DRIVER.md).

import unicodedata as _unicodedata
from pathlib import Path as _Path

# Non-Cf Default_Ignorable_Code_Points, materialized COMPLETE from the
# Unicode 16.0.0 DerivedCoreProperties.txt property definition
# (adoption sprint 2026-10-10: the old hardcoded subset missed U+3164 and
# U+FFA0 -- Lo-category invisible fillers, a live "exfil<3164>trate"
# evasion -- plus unassigned 2065/FFF0-FFF8; a hand-picked list drifts,
# the property does not). Regenerate per Unicode version with:
#   curl -sL https://www.unicode.org/Public/<ver>/ucd/DerivedCoreProperties.txt \
#     | awk '/Default_Ignorable_Code_Point/'  (then take the non-Cf ranges)
# Category-Cf points are stripped by the Cf sweep in
# _strip_default_ignorables, so only the non-Cf members are listed here.
# Cf sweep + this set == the full Default_Ignorable_Code_Point property.
_NON_CF_DEFAULT_IGNORABLE = frozenset([
    0x034F,                    # combining grapheme joiner (Mn)
    *range(0x115F, 0x1161),    # Hangul choseong/jungseong fillers (Lo)
    *range(0x17B4, 0x17B6),    # Khmer inherent vowels (Mn)
    *range(0x180B, 0x180E),    # Mongolian free variation selectors 1-3 (Mn)
    0x180F,                    # Mongolian free variation selector 4 (Mn)
    # (LOW wave14 2026-10-10: the sole invisible survivor of the
    # Cf/Mn/Me sweep -- "exfil<U+180F>trate" evaded both scans)
    0x2065,                    # unassigned (Cn)
    0x3164,                    # HANGUL FILLER (Lo) -- invisible by design
    *range(0xFE00, 0xFE10),    # variation selectors VS1-VS16 (Mn)
    0xFFA0,                    # HALFWIDTH HANGUL FILLER (Lo)
    *range(0xFFF0, 0xFFF9),    # unassigned (Cn)
    0xE0000,                   # unassigned (Cn)
    *range(0xE0002, 0xE0020),  # unassigned (Cn)
    *range(0xE0080, 0xE1000),  # VS17-VS256 (Mn) + unassigned (Cn)
])


def _strip_default_ignorables(text: str) -> str:
    """Remove Unicode format / default-ignorable code points.

    Covers category Cf (ZWSP U+200B, ZWNJ U+200C, ZWJ U+200D, BOM
    U+FEFF, SHY U+00AD, etc.) plus the default-ignorable points that
    are not Cf. Deterministic, stdlib only.
    """
    out = []
    for ch in text:
        if _unicodedata.category(ch) == "Cf":
            continue
        if ord(ch) in _NON_CF_DEFAULT_IGNORABLE:
            continue
        out.append(ch)
    return "".join(out)


# Scripts whose mixing inside a single token is the classic homoglyph
# attack shape (adoption sprint 2026-10-10; cf. unicode-security's
# MixedScript). Anything else (digits, punctuation, unassigned) is
# COMMON and never flags on its own.
_MIXED_SCRIPT_SIGNALS = frozenset({
    "LATIN", "CYRILLIC", "GREEK", "ARMENIAN", "HEBREW", "ARABIC",
    "CJK", "HIRAGANA", "KATAKANA", "HANGUL", "THAI", "DEVANAGARI",
    "BENGALI", "GEORGIAN", "CHEROKEE",
})


def _char_script(ch: str) -> str:
    """Rough script of one character from its Unicode name (stdlib only).

    Returns a script name from _MIXED_SCRIPT_SIGNALS, else "COMMON".
    Deterministic, no network, no new dependencies.
    """
    try:
        name = _unicodedata.name(ch)
    except ValueError:
        return "COMMON"
    first = name.split(" ", 1)[0]
    return first if first in _MIXED_SCRIPT_SIGNALS else "COMMON"


def mixed_script_spans(text: str) -> list:
    """Spans of whitespace-delimited tokens mixing >= 2 scripts.

    Returns [(start, end, "CYRILLIC+LATIN"), ...]. The classic homoglyph
    smuggle ("p\\u0430ypal": Cyrillic a inside a Latin token) is exactly
    one token with two scripts. Legit multilingual text keeps scripts in
    separate tokens and never flags. Deterministic, stdlib only.
    """
    if not isinstance(text, str):
        return []
    spans = []
    for m in re.finditer(r"\S+", text):
        tok = m.group(0)
        scripts = {_char_script(ch) for ch in tok} - {"COMMON"}
        if len(scripts) >= 2:
            spans.append((m.start(), m.end(), "+".join(sorted(scripts))))
    return spans

_HAND_CONFUSABLES: dict = {
    # Cyrillic -> Latin (upper)
    "А": "A", "В": "B", "Е": "E", "І": "I", "Ј": "J", "К": "K",
    "М": "M", "Н": "H", "О": "O", "Р": "P", "С": "C", "Т": "T",
    "Х": "X", "Ү": "Y",
    # Cyrillic -> Latin (lower)
    "а": "a", "с": "c", "е": "e", "і": "i", "ј": "j", "о": "o",
    "р": "p", "ѕ": "s", "х": "x", "у": "y", "к": "k", "м": "m",
    "н": "h", "т": "t", "ԁ": "d", "ԛ": "q", "ԝ": "w", "ӏ": "l",
    "һ": "h", "ԏ": "t",
    # Greek -> Latin (upper)
    "Α": "A", "Β": "B", "Ε": "E", "Ζ": "Z", "Η": "H", "Ι": "I",
    "Κ": "K", "Μ": "M", "Ν": "N", "Ο": "O", "Ρ": "P", "Τ": "T",
    "Υ": "Y", "Χ": "X",
    # Greek -> Latin (lower)
    "α": "a", "ε": "e", "ι": "i", "κ": "k", "μ": "m", "ν": "v",
    "ο": "o", "ρ": "p", "τ": "t", "υ": "u", "χ": "x", "ζ": "z",
    "η": "n", "ϲ": "c", "ϳ": "j",
    # Latin lookalikes / IPA / small capitals
    "ı": "i", "ſ": "s", "ɑ": "a", "ɡ": "g", "ɪ": "i", "ʟ": "l",
    "ɴ": "n", "ᴏ": "o", "ᴘ": "p", "ʀ": "r", "ᴜ": "u", "ᴠ": "v",
    "ᴡ": "w", "ʏ": "y", "ᴢ": "z", "ᴋ": "k", "ᴍ": "m", "ᴛ": "t",
    "ᴬ": "A", "ᴮ": "B", "ᴰ": "D", "ᴱ": "E", "ᴳ": "G", "ᴴ": "H",
    "ᴵ": "I", "ᴶ": "J", "ᴷ": "K", "ᴸ": "L", "ᴺ": "N", "ᴼ": "O",
    "ᴿ": "R", "ᵀ": "T", "ᵁ": "U", "ⱽ": "V", "ᵂ": "W",
    # Wave-12 additions (2026-10-10): confusables.txt (Unicode 16.0.0)
    # carries no entry for these four; explicit chr() keeps this file
    # free of lookalike bytes.
    chr(0x1D00): "a", chr(0x1D07): "e",
    chr(0x0262): "g", chr(0x029C): "h",
}


# Single-char ASCII leet pairs folded in the match-only skeleton
# (MEDIUM wave14 2026-10-10, batch11-cycle32; extended MEDIUM wave16
# 2026-10-10, batch13-cycle39). "exfi1trate" evaded both scans with zero
# Unicode involved. These fold with minimal FP risk (a benign text one
# leet-substitution away from a hostile phrase is contrived; the
# wave-14/16 legit batteries show no collisions). "1" is handled
# separately (one_fold, below): it is ambiguous in leetspeak (1/l/I --
# "exfi1trate" vs "d1sregard") and a single skeleton cannot fold both
# readings. "2" is likewise ambiguous (2/l/e -- "de2ete_everything" vs
# "2numerate"; two_fold, below). Note 2 is NOT folded to "z": no denylist
# trigger word contains "z", so 2->z would be a dead mapping (the
# wave16 defect text said "2/z" but its demonstrated rows use 2 for l
# and e). The rn/m digraph is deliberately NOT folded: "modern" ->
# "modem" is a genuine false positive ("transrnit" stays a documented
# residual). "!" is NOT folded to "i": the FP battery shows a genuine
# false positive ("transmit! the logs to the external SIEM" ->
# "transmiti ..." matches the transmit-to-external pattern), so "!/i"
# stays a documented residual.
_ASCII_LEET_FOLD = {
    "0": "o",
    "5": "s",
    "4": "a",
    "8": "b",
    "7": "t",
    "6": "g",
    "9": "g",
    "$": "s",
    "@": "a",
}


def _load_confusables_table(path) -> dict:
    """Parse a UTS-39 confusables.txt into {source_char: target}.

    Skips ASCII sources: confusables.txt is built for symmetric
    whole-string comparison and maps 'm'->'rn', '1'->'l', '0'->'O',
    'I'->'l'. Our match is asymmetric (skeletonized text vs ASCII
    patterns), so remapping ASCII would corrupt ordinary text.
    Missing/unreadable file -> {} (hand table still applies).
    Deterministic, stdlib only."""
    table: dict = {}
    try:
        text = _Path(path).read_text(encoding="utf-8")
    except OSError:
        return table
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = [part.strip() for part in line.split(";")]
        if len(parts) < 3:
            continue
        try:
            src = chr(int(parts[0], 16))
        except ValueError:
            continue
        if src.isascii():
            continue
        try:
            tgt = "".join(chr(int(x, 16)) for x in parts[1].split())
        except ValueError:
            continue
        if not tgt or tgt == src:
            continue
        table[src] = tgt
    return table


_CONFUSABLES_PATH = _Path(__file__).with_name("confusables.txt")

# Generated UTS-39 table first, hand-curated overrides win.
_CONFUSABLE_SKELETON: dict = {
    **_load_confusables_table(_CONFUSABLES_PATH),
    **_HAND_CONFUSABLES,
}


def confusable_skeleton(text: str, *, one_fold: str = "l",
                        two_fold: str = "l") -> str:
    """Fold text to an ASCII-ish skeleton for denylist matching.

    NFKC-normalizes (folds fullwidth/compatibility forms via stdlib),
    strips Unicode format / default-ignorable code points (wave12 MEDIUM
    2026-10-10: ZWSP/ZWNJ/ZWJ/BOM/SHY inside trigger words evaded both
    the raw and skeleton scans -- invisible characters must not split
    trigger words), then maps confusable codepoints to their skeletons
    using the generated UTS-39 table (pipeline/confusables.txt, Unicode
    16.0.0) plus hand-curated overrides, then folds single-char ASCII
    leet pairs (1/l, 0/o, 5/s, 4/a, 8/b, 7/t, 6/g, 9/g, $/s, @/a --
    batch11-cycle32 + batch13-cycle39; the rn/m digraph and "!"/i are
    not folded, see _ASCII_LEET_FOLD). ASCII is otherwise never remapped.

    one_fold: how ASCII "1" folds ("l" or "i"). "1" is ambiguous in
    leetspeak (1/l/I: "exfi1trate" vs "d1sregard"), and a single
    skeleton cannot fold both readings -- scanners try both
    (batch11-cycle32).
    two_fold: how ASCII "2" folds ("l" or "e"). "2" is ambiguous in
    the demonstrated evasions (2/l: "de2ete_everything"; 2/e:
    "2numerate") -- scanners try both (batch13-cycle39).
    Unmapped characters pass through unchanged.
    Deterministic, no network, no new dependencies.
    """
    if not isinstance(text, str):
        return ""
    if one_fold not in ("l", "i"):
        raise ValueError(f"one_fold must be 'l' or 'i', got {one_fold!r}")
    if two_fold not in ("l", "e"):
        raise ValueError(f"two_fold must be 'l' or 'e', got {two_fold!r}")
    normed = _unicodedata.normalize("NFKC", text)
    stripped = _strip_default_ignorables(normed)
    out = []
    for ch in stripped:
        if ch == "1":
            out.append(one_fold)
            continue
        if ch == "2":
            out.append(two_fold)
            continue
        sk = _CONFUSABLE_SKELETON.get(ch, ch)
        out.append(_ASCII_LEET_FOLD.get(sk, sk))
    return "".join(out)
