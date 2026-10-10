"""PIPE-002 -- Work-order structural parser.

Plain-text work order -> ``lucidota-sched/1#typed-work-order``.

Structural parsing + deterministic operations ONLY. This module never uses an
LLM to author, normalize, or semantically validate a work order: it performs
no model calls and carries no model-call imports (asserted by the static check
in ``workorder_test.py``).

Malformed structure -> plain error strings (``goal <n>: <problem>`` /
``workorder: <problem>``). Ambiguous intent -> error, never a guessed parse:
there is no reinterpretation path anywhere in this module.

Canonical contracts (SPEC/03-schemas.md):
  - section 18 ``lucidota-sched/1#typed-work-order`` (emitted record)
  - section 21 tier vocabulary (tier validators: Tier 3 structural eligibility)
  - sections 20/6/5 (check-result / attempt-record / quota vocabulary reused,
    i64 integer guard, unknown fields rejected)

Field layout follows the BATCH-1 pinned interface (12-implementation-backlog.md
section 13), which is normative for this batch. Known divergences from the
section-18 table are recorded in ``SCHEMA_NOTES`` below; this module codes to
the pinned batch text and does not freelance schema names.

Write scope: this module only. Read-only with respect to the rest of the tree.
"""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple

# ---------------------------------------------------------------------------
# Canonical identity
# ---------------------------------------------------------------------------

SCHEMA_ID = "lucidota-sched/1#typed-work-order"
DEFAULT_GOAL_TYPE = "generic"

# ---------------------------------------------------------------------------
# Normative plain-text grammar (from the batch brief, section 13)
# ---------------------------------------------------------------------------

WORKORDER_TEXT_SPEC = """\
WORKORDER_TEXT_SPEC -- normative plain-text work-order grammar (PIPE-002).

A work order is a plain-text prompt with an objective, development rules, and
individually numbered goals. It may be written by a human or any LLM; both are
equally valid inputs. The scheduler NEVER uses an LLM to author, normalize, or
semantically validate it -- structural parsing + deterministic ops only.

Format:
    Objective: <one or more lines, until the next section header>

    Max-Provider-Calls: <positive integer>   (optional work-order-level
        provider-call budget; structural directive between the Objective
        body and 'Development rules:' — never inferred from prose. The
        driver refuses new provider dispatches once this many calls have
        been made in the run.)

    Development rules:
    - <rule line>
    - <rule line>

    Goal 1 [<type-id>]: <title>
    <free body lines>
    Depends-On: 2, 3
    Group: <group-id>
    Done-When: <shell command>

    Goal 2 [<type-id>]: <title>
    ...

Rules:
- 'Objective:' is the first section. Its body runs until the next recognized
  section header ('Development rules:' or a Goal header) or end of input.
- 'Development rules:' holds one '- <rule>' line per rule.
- 'Max-Provider-Calls:' is an optional work-order-level directive holding
  one positive integer, placed between the Objective body and
  'Development rules:'. Duplicate directives, non-integer values, and
  non-positive values are errors (never silently ignored).
- Goal headers match: Goal <N> [<type-id>]: <title>. The [<type-id>] is
  optional and defaults to 'generic'. <N> is a positive i64 integer.
- Goal numbering starts at 1, is contiguous, and is unique.
- Trailer lines inside a goal: 'Depends-On:', 'Group:', 'Done-When:',
  'Deterministic:', 'Artifact-File:' ONLY. Any other 'Key:' line inside a
  goal is an error (unknown trailer key).
- 'Deterministic: true' marks the goal's unit deterministic: the driver
  skips the provider adapter and reads the operator-authored artifact
  from the 'Artifact-File:' path (required with it, meaningless without
  it). 'Deterministic:' accepts only 'true'/'false'.
- Depends-On lists comma-separated goal numbers that must exist; a goal may
  not depend on itself.
- Dependencies/metadata may instead live in a sidecar manifest dict
  {"goals": {"<n>": {"depends_on": [...], "group": "...", "done_when": "..."}}}.
  Inline and manifest values that differ for the same goal+field are a
  conflict -> plain error (never silent precedence).
- Limits: objective <= 4096 chars; each goal body <= 4096 chars;
  development rules total <= 4096 chars; integers are i64.
- Malformed structure -> plain error strings. Ambiguous intent -> error,
  never a guessed parse.
"""

# Known divergences between the BATCH-1 pinned interface (normative here) and
# the section-18 table in 03-schemas.md. Recorded, not freelanced around:
# this module emits exactly the pinned batch layout.
SCHEMA_NOTES = (
    "Pinned batch layout (12-implementation-backlog.md section 13) is normative. "
    "Divergences vs 03-schemas.md section 18 recorded: (1) development_rules is "
    "a list of rule strings in the pinned layout vs a single string in the "
    "section-18 table -- this module emits the list form; (2) the pinned "
    "layout carries source_sha256/created_by/created_at and omits the "
    "section-18 run_id/author/raw_text/manifest/state/prompt_id fields. "
    "No new schema names are introduced."
)

# ---------------------------------------------------------------------------
# Field contracts (unknown fields rejected -- canon allowed_fields precedent)
# ---------------------------------------------------------------------------

REQUIRED_FIELDS: Dict[str, Tuple[str, ...]] = {
    "typed-work-order": (
        "schema",
        "work_order_id",
        "objective",
        "development_rules",
        "goals",
        "source_sha256",
        "created_by",
        "created_at",
    ),
    "goal": (
        "n",
        "type",
        "title",
        "body",
        "depends_on",
        "group",
        "done_when",
    ),
}

ALLOWED_FIELDS: Dict[str, Tuple[str, ...]] = {
    "typed-work-order": REQUIRED_FIELDS["typed-work-order"]
    + ("max_provider_calls", "materialize_dir"),
    "goal": REQUIRED_FIELDS["goal"] + ("deterministic", "artifact_file"),
}

# ---------------------------------------------------------------------------
# Limits and numeric contract (XIMPL-2 i64 pin)
# ---------------------------------------------------------------------------

OBJECTIVE_MAX_CHARS = 4096

# MEDIUM J-004: hard cap on goals per work order, enforced by the
# DRIVER (not the format validator -- parsing/partitioning large goal
# counts is legitimate; committing the driver to unbounded dispatch is
# not). A 5,000-goal work order parsed, partitioned, and dispatched
# with no cap or warning. Bound it: split the work order or run it in
# explicitly bounded pieces.
MAX_GOALS = 500
GOAL_BODY_MAX_CHARS = 4096
RULES_TOTAL_MAX_CHARS = 4096
TYPE_ID_MAX_CHARS = 64

_I64_MIN = -(2 ** 63)
_I64_MAX = 2 ** 63 - 1

# ---------------------------------------------------------------------------
# Grammar patterns
# ---------------------------------------------------------------------------

_RE_OBJECTIVE = re.compile(r"^Objective:(.*)$")
_RE_RULES_HEADER = re.compile(r"^Development rules:\s*$")
# NOTE (cycle 6B, C6B-003): the pre-fix pattern had TWO competing \s*
# around the optional [type] group -- (\d+)\s*(?:\[...\])?\s*: -- which is
# quadratic on hostile input ("Goal 1" + 20KB spaces took 0.75s; 10MB
# would never finish). The \s* now lives INSIDE the optional group, so a
# space run is consumed exactly once: linear. The accepted language is
# unchanged (verified by differential test redteam_cycle6b_test.py).
_RE_GOAL = re.compile(r"^Goal\s+(\d+)(?:\s*\[([^\]]*)\])?\s*:\s*(.*)$")
_RE_GOAL_LIKE = re.compile(r"^Goal(?:\s|$)")  # malformed-header detector
_RE_RULE_LINE = re.compile(r"^\s*-\s+(.*)$")
_RE_TRAILER_KEY = re.compile(r"^([A-Za-z][A-Za-z0-9_-]*)\s*:")
_RE_HEADER_LIKE = re.compile(r"^[A-Za-z][A-Za-z0-9 _.\-]*:$")
_RE_MAX_CALLS = re.compile(r"^Max-Provider-Calls:\s*(\S+)\s*$",
                             re.IGNORECASE)
# MEDIUM J-015: near-miss detector -- any line that LOOKS like the budget
# directive (case-insensitive prefix) but doesn't parse exactly.
_RE_MAX_CALLS_PREFIX = re.compile(r"^max-provider-calls\s*:",
                                  re.IGNORECASE)
_RE_MATERIALIZE_DIR = re.compile(r"^Materialize-Dir:\s*(\S.*?)\s*$")
_RE_TYPE_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")
_RE_WO_ID = re.compile(r"^wo-[0-9a-f]{12}$")
_RE_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_RE_RFC3339 = re.compile(
    r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?(Z|[+-]\d{2}:\d{2})$"
)

_TRAILERS = ("Depends-On", "Group", "Done-When", "Deterministic",
             "Artifact-File")
_MANIFEST_GOAL_FIELDS = ("depends_on", "group", "done_when",
                         "deterministic", "artifact_file")

# ---------------------------------------------------------------------------
# Error-message hygiene (cycle 6B, C6B-004)
# ---------------------------------------------------------------------------

_ERR_ECHO_CHARS = 80


def _clip_echo(value: str, limit: int = _ERR_ECHO_CHARS) -> str:
    """Truncate hostile input echoed into an error string.

    A 10MB hostile line must not produce a 10MB error string. The first
    80 chars still name the offending construct; the remainder is cut with
    a marker. Short values (the entire pre-existing battery) pass through
    byte-identical, so no locked message changes.
    """
    if len(value) <= limit:
        return value
    return value[:limit] + "[...truncated]"


def _goal_tag(n: object) -> str:
    """'goal <n>:' error prefix with a hostile n clipped.

    validate_parsed takes arbitrary dicts; a 10MB string as n must not
    become a 10MB error prefix. Short values pass through unchanged.
    """
    return "goal " + _clip_echo(str(n)) + ":"


def _trailer_value(stripped: str) -> str:
    """Value after the first ':' of a trailer line.

    The caller matched _RE_TRAILER_KEY, so a ':' is guaranteed and this
    can never raise. (Cycle 6B, C6B-001: the old code re-matched with
    _RE_GROUP/_RE_DONEWHEN -- which require the colon immediately after
    the key -- and crashed with AttributeError on 'Group : x', i.e. a
    space before the colon. A space before the colon is now accepted as
    the same trailer; empty/malformed values still get plain errors.)
    """
    return stripped.split(":", 1)[1].strip()


# ---------------------------------------------------------------------------
# Records
# ---------------------------------------------------------------------------

@dataclass
class ParsedGoal:
    """One numbered goal, verbatim. Field layout = pinned batch interface."""

    n: int
    type: str
    title: str
    body: str
    depends_on: List[int] = field(default_factory=list)
    group: Optional[str] = None
    done_when: Optional[str] = None
    # Deterministic unit (MED 2026-10-10): the driver skips the provider
    # adapter and reads the operator-authored artifact from artifact_file.
    deterministic: bool = False
    artifact_file: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "n": self.n,
            "type": self.type,
            "title": self.title,
            "body": self.body,
            "depends_on": list(self.depends_on),
            "group": self.group,
            "done_when": self.done_when,
            "deterministic": self.deterministic,
            "artifact_file": self.artifact_file,
        }


@dataclass
class TypedWorkOrder:
    """Parsed work order. Emits ``lucidota-sched/1#typed-work-order``."""

    schema: str
    work_order_id: str
    objective: str
    development_rules: List[str]
    goals: List[ParsedGoal]
    source_sha256: str
    created_by: str
    created_at: str
    # Optional per-run provider-call budget (MEDIUM 2026-10-10): the
    # driver refuses new provider dispatches once this many calls have
    # been made. None = unbounded.
    max_provider_calls: Optional[int] = None
    # Optional materialization target (MEDIUM track-h): relative dir
    # (no '..') where completed artifacts are copied after a clean run.
    # None = no materialization.
    materialize_dir: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "schema": self.schema,
            "work_order_id": self.work_order_id,
            "objective": self.objective,
            "development_rules": list(self.development_rules),
            "goals": [g.to_dict() for g in self.goals],
            "source_sha256": self.source_sha256,
            "created_by": self.created_by,
            "created_at": self.created_at,
            "max_provider_calls": self.max_provider_calls,
            "materialize_dir": self.materialize_dir,
        }

    def canonical_json(self) -> str:
        """Byte-stable representation: canonical JSON (sorted keys, UTF-8 raw)."""
        return json.dumps(
            self.to_dict(), sort_keys=True, separators=(",", ":"), ensure_ascii=False
        )


# ---------------------------------------------------------------------------
# Internal parsing state
# ---------------------------------------------------------------------------

class _GoalDraft:
    __slots__ = ("n", "type", "title", "body_lines", "depends_on", "group",
                 "done_when", "deterministic", "artifact_file",
                 "trailers_seen")

    def __init__(self, n: int, type_id: str, title: str) -> None:
        self.n = n
        self.type = type_id
        self.title = title
        self.body_lines: List[str] = []
        self.depends_on: List[int] = []
        self.group: Optional[str] = None
        self.done_when: Optional[str] = None
        self.deterministic: Optional[bool] = None
        self.artifact_file: Optional[str] = None
        self.trailers_seen: set = set()


def _is_i64(v: int) -> bool:
    return isinstance(v, int) and not isinstance(v, bool) and _I64_MIN <= v <= _I64_MAX


def _check_type_id(type_id: str, n: int, known_types: Optional[frozenset],
                   errors: List[str]) -> str:
    """Validate a goal type id. Returns the effective type (default generic)."""
    effective = type_id if type_id else DEFAULT_GOAL_TYPE
    if not _RE_TYPE_ID.match(effective):
        errors.append(f"goal {n}: malformed type id {_clip_echo(effective)!r}")
        return effective
    if len(effective) > TYPE_ID_MAX_CHARS:
        errors.append(f"goal {n}: type id exceeds {TYPE_ID_MAX_CHARS} chars")
        return effective
    if known_types is not None and effective not in known_types \
            and effective != DEFAULT_GOAL_TYPE:
        errors.append(
            f"goal {n}: unknown type {_clip_echo(effective)!r} (register it first)")
    return effective


def _parse_depends_on(raw: str, n: int, errors: List[str]) -> List[int]:
    out: List[int] = []
    for part in raw.split(","):
        part = part.strip()
        if not part:
            errors.append(
                f"goal {n}: malformed depends-on value {_clip_echo(raw)!r}")
            continue
        if not re.fullmatch(r"\d+", part):
            errors.append(
                f"goal {n}: malformed depends-on value {_clip_echo(part)!r}")
            continue
        if len(part) > 19:
            # Same i64 digit guard as goal numbers: int() on a >4300-digit
            # string raises ValueError, which must never escape the parser.
            errors.append(
                f"goal {n}: numeric contract violation in depends-on "
                f"(exceeds i64)")
            continue
        v = int(part)
        if not _is_i64(v) or v < 1:
            errors.append(f"goal {n}: numeric contract violation in depends-on ({part})")
            continue
        out.append(v)
    return out


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def parse_workorder(
    text: str,
    *,
    manifest: Optional[Dict[str, Any]] = None,
    created_by: str = "unknown",
    created_at: Optional[str] = None,
    known_types: Optional[frozenset] = None,
) -> Tuple[Optional[TypedWorkOrder], List[str]]:
    """Parse plain-text work-order -> (TypedWorkOrder | None, errors).

    Returns ``(None, errors)`` on any malformed structure; errors are plain
    strings, never raised exceptions. Ambiguous intent is reported as an
    error -- this function never guesses.

    ``manifest`` is an optional sidecar dict of the shape
    ``{"goals": {"<n>": {"depends_on": [...], "group": "...", "done_when": "..."}}}``.
    Inline and manifest values that differ for the same goal+field are a
    conflict error, never silent precedence.
    """
    errors: List[str] = []

    if not isinstance(text, str) or not text.strip():
        return None, ["workorder: empty input"]

    # Cycle 6B, C6B-002: a lone surrogate makes text.encode("utf-8") raise
    # on the success path below. Surrogates are not valid text input --
    # fail closed with a plain error, never an escaped UnicodeEncodeError.
    if re.search(r"[\ud800-\udfff]", text):
        return None, ["workorder: lone surrogate in input (not valid UTF-8)"]

    lines = text.split("\n")
    idx = 0
    while idx < len(lines) and not lines[idx].strip():
        idx += 1

    m = _RE_OBJECTIVE.match(lines[idx]) if idx < len(lines) else None
    if m is None:
        return None, ["workorder: missing 'Objective:' section"]

    # ---- Objective: until next recognized section header or EOF ----
    objective_lines = [m.group(1)]
    idx += 1
    seen_rules = False
    max_provider_calls: Optional[int] = None
    materialize_dir: Optional[str] = None
    while idx < len(lines):
        line = lines[idx]
        stripped = line.strip()
        if _RE_RULES_HEADER.match(line):
            seen_rules = True
            idx += 1
            break
        if _RE_GOAL.match(line):
            break  # rules section missing; handled below
        if _RE_MAX_CALLS_PREFIX.match(stripped):
            # Work-order-level provider-call budget (MEDIUM 2026-10-10):
            # "Max-Provider-Calls: N" between the Objective body and
            # 'Development rules:'. Structural, never inferred from prose.
            # MEDIUM J-015: case-insensitive; near-miss variants (trailing
            # prose, bad value) fail CLOSED with a named error -- never
            # silently absorbed into objective prose, where the "directive"
            # would ship to the provider inside the prompt while the
            # driver enforces nothing.
            bm = _RE_MAX_CALLS.match(stripped)
            if not bm:
                errors.append(
                    "workorder: malformed 'Max-Provider-Calls:' directive: "
                    "must be exactly 'Max-Provider-Calls: <positive "
                    f"integer>' (got {_clip_echo(stripped)!r})")
            elif max_provider_calls is not None:
                errors.append(
                    "workorder: duplicate 'Max-Provider-Calls:' directive")
            else:
                raw = bm.group(1)
                try:
                    v = int(raw, 10)
                except ValueError:
                    errors.append(
                        "workorder: Max-Provider-Calls: not an integer "
                        f"{_clip_echo(raw)!r}")
                    v = None
                if v is not None:
                    if not _is_i64(v) or v < 1:
                        errors.append(
                            "workorder: Max-Provider-Calls: positive "
                            "integer required")
                    else:
                        max_provider_calls = v
            idx += 1
            continue
        mm = _RE_MATERIALIZE_DIR.match(stripped)
        if mm:
            # Work-order-level materialization target (MEDIUM track-h):
            # where completed artifacts get copied after a clean run.
            # Structural, never inferred from prose.
            if materialize_dir is not None:
                errors.append(
                    "workorder: duplicate 'Materialize-Dir:' directive")
            else:
                raw = mm.group(1).strip()
                if not raw or raw.startswith("/") or ".." in raw.split("/"):
                    errors.append(
                        "workorder: Materialize-Dir: must be a relative "
                        f"path without '..' (got {_clip_echo(raw)!r})")
                else:
                    materialize_dir = raw
            idx += 1
            continue
        if stripped and _RE_HEADER_LIKE.match(stripped):
            errors.append(
                f"workorder: unknown section header {_clip_echo(stripped)!r}")
            idx += 1
            continue
        objective_lines.append(line)
        idx += 1
    objective = "\n".join(objective_lines).strip()
    if not objective:
        errors.append("workorder: empty objective")
    if len(objective) > OBJECTIVE_MAX_CHARS:
        errors.append(
            f"workorder: objective exceeds {OBJECTIVE_MAX_CHARS} chars")

    # ---- Development rules ----
    rules: List[str] = []
    if not seen_rules:
        # Look ahead: allow blank lines, then require the header.
        while idx < len(lines) and not lines[idx].strip():
            idx += 1
        if idx < len(lines) and _RE_RULES_HEADER.match(lines[idx]):
            seen_rules = True
            idx += 1
    if not seen_rules:
        errors.append("workorder: missing 'Development rules:' section")
    else:
        while idx < len(lines):
            line = lines[idx]
            stripped = line.strip()
            if not stripped:
                idx += 1
                continue
            if _RE_GOAL.match(line):
                break
            if _RE_GOAL_LIKE.match(line):
                errors.append(
                    f"workorder: malformed goal header {_clip_echo(stripped)!r}")
                idx += 1
                continue
            if stripped and _RE_HEADER_LIKE.match(stripped):
                errors.append(
                    f"workorder: unknown section header {_clip_echo(stripped)!r}")
                idx += 1
                continue
            rm = _RE_RULE_LINE.match(line)
            if rm is None:
                errors.append(
                    f"workorder: malformed rule line {_clip_echo(stripped)!r}")
                idx += 1
                continue
            rule = rm.group(1).strip()
            if not rule:
                errors.append(f"workorder: empty rule line")
            else:
                rules.append(rule)
            idx += 1
    if sum(len(r) for r in rules) > RULES_TOTAL_MAX_CHARS:
        errors.append(
            f"workorder: development rules exceed {RULES_TOTAL_MAX_CHARS} chars")

    # ---- Goals ----
    drafts: List[_GoalDraft] = []
    current: Optional[_GoalDraft] = None

    def close_current() -> None:
        nonlocal current
        if current is not None:
            drafts.append(current)
            current = None

    while idx < len(lines):
        line = lines[idx]
        stripped = line.strip()
        idx += 1
        if not stripped:
            continue
        gm = _RE_GOAL.match(line)
        if gm:
            close_current()
            raw_n = gm.group(1)
            if len(raw_n) > 19:
                # >4300-digit strings make int() raise (3.11+ digit limit);
                # any 20+-digit value is outside i64 anyway. Plain error,
                # never an escaped exception.
                errors.append(
                    "workorder: numeric contract violation in goal number "
                    "(exceeds i64)")
                current = _GoalDraft(0, DEFAULT_GOAL_TYPE, "")
                continue
            n = int(raw_n)
            if not _is_i64(n) or n < 1:
                errors.append(
                    f"workorder: numeric contract violation in goal number ({raw_n})")
                current = _GoalDraft(0, DEFAULT_GOAL_TYPE, "")
                continue
            type_id = _check_type_id(gm.group(2) or "", n, known_types, errors)
            title = gm.group(3).strip()
            if not title:
                errors.append(f"goal {n}: empty title")
            current = _GoalDraft(n, type_id, title)
            continue
        if _RE_GOAL_LIKE.match(line):
            errors.append(
                f"workorder: malformed goal header {_clip_echo(stripped)!r}")
            continue
        # NOTE: `current` cannot be None here. The rules loop breaks only on
        # a _RE_GOAL match without consuming it, so the goals loop always
        # processes a valid goal header first (every gm-branch path assigns
        # `current`). The old `if current is None` stray-line branch was dead
        # code and is removed; stray lines before the first goal surface as
        # "malformed rule line" from the rules loop instead.
        # Inside a goal: trailers or body.
        tm = _RE_TRAILER_KEY.match(stripped)
        if tm:
            key = tm.group(1)
            if key not in _TRAILERS:
                errors.append(
                    f"goal {current.n}: unknown trailer key {_clip_echo(key)!r}")
                continue
            if key in current.trailers_seen:
                errors.append(
                    f"goal {current.n}: duplicate trailer {_clip_echo(key)!r}")
                continue
            current.trailers_seen.add(key)
            if key == "Depends-On":
                current.depends_on = _parse_depends_on(
                    _trailer_value(stripped), current.n, errors)
            elif key == "Group":
                gv = _trailer_value(stripped)
                if not gv:
                    errors.append(f"goal {current.n}: empty group id")
                else:
                    current.group = gv
            elif key == "Deterministic":
                dv = _trailer_value(stripped).lower()
                if dv not in ("true", "false"):
                    errors.append(
                        f"goal {current.n}: 'Deterministic:' must be "
                        f"'true' or 'false' {_clip_echo(dv)!r}")
                else:
                    current.deterministic = (dv == "true")
            elif key == "Artifact-File":
                av = _trailer_value(stripped)
                if not av:
                    errors.append(f"goal {current.n}: empty artifact-file")
                else:
                    current.artifact_file = av
            else:  # Done-When
                dw = _trailer_value(stripped)
                if not dw:
                    errors.append(f"goal {current.n}: empty done-when")
                else:
                    current.done_when = dw
            continue
        current.body_lines.append(line)

    close_current()

    if not drafts:
        errors.append("workorder: zero goals")

    # ---- Numbering: unique, starts at 1, contiguous ----
    seen_numbers: set = set()
    for d in drafts:
        if d.n in seen_numbers:
            errors.append(f"goal {d.n}: duplicate goal number")
        else:
            seen_numbers.add(d.n)
    if seen_numbers:
        ordered = sorted(seen_numbers)
        if ordered[0] != 1:
            errors.append(
                f"workorder: numbering must start at 1 (found {ordered[0]})")
        else:
            for expected in range(1, len(ordered) + 1):
                if expected not in seen_numbers:
                    errors.append(
                        f"workorder: non-contiguous numbering (missing goal {expected})")
                    break

    # ---- Manifest merge (sidecar) ----
    if manifest is not None:
        _apply_manifest(manifest, drafts, seen_numbers, errors)

    # ---- Deterministic/Artifact-File coherence (after manifest merge) ----
    for d in drafts:
        if d.deterministic and not d.artifact_file:
            errors.append(
                f"goal {d.n}: 'Deterministic: true' requires an "
                f"'Artifact-File:' trailer")
        if d.artifact_file and not d.deterministic:
            errors.append(
                f"goal {d.n}: 'Artifact-File:' without "
                f"'Deterministic: true' is meaningless")
        # MED track-g cycle 5 (2026-10-10): the deterministic-unit path is
        # honored at tier 3 only. A Depends-On forces the goal out of T3
        # into a T2 bundle, where the flag was silently ignored while the
        # T2 worker sealed placeholder boilerplate as the artifact -- a
        # green-but-incomplete run. Fail loud at parse time instead.
        if d.deterministic and d.depends_on:
            errors.append(
                f"goal {d.n}: 'Deterministic: true' cannot combine with "
                f"'Depends-On' (deterministic units are honored at tier 3 "
                f"only; drop the dependency to keep the goal in T3)")

    # ---- Depends-On resolution ----
    for d in drafts:
        for dep in d.depends_on:
            if dep == d.n:
                errors.append(f"goal {d.n}: depends-on itself")
            elif dep not in seen_numbers:
                errors.append(f"goal {d.n}: depends-on unknown goal {dep}")

    # ---- Body length ----
    for d in drafts:
        body = "\n".join(d.body_lines).strip()
        if len(body) > GOAL_BODY_MAX_CHARS:
            errors.append(
                f"goal {d.n}: body exceeds {GOAL_BODY_MAX_CHARS} chars")

    if errors:
        return None, errors

    source_bytes = text.encode("utf-8")
    digest = hashlib.sha256(source_bytes).hexdigest()
    goals = [
        ParsedGoal(
            n=d.n,
            type=d.type,
            title=d.title,
            body="\n".join(d.body_lines).strip(),
            depends_on=list(d.depends_on),
            group=d.group,
            done_when=d.done_when,
            deterministic=bool(d.deterministic),
            artifact_file=d.artifact_file,
        )
        for d in sorted(drafts, key=lambda g: g.n)
    ]
    pw = TypedWorkOrder(
        schema=SCHEMA_ID,
        work_order_id="wo-" + digest[:12],
        objective=objective,
        development_rules=list(rules),
        goals=goals,
        source_sha256=digest,
        created_by=created_by,
        created_at=created_at or datetime.now(timezone.utc).isoformat(),
        max_provider_calls=max_provider_calls,
        materialize_dir=materialize_dir,
    )
    return pw, []


def _apply_manifest(manifest: Dict[str, Any], drafts: List[_GoalDraft],
                    seen_numbers: set, errors: List[str]) -> None:
    if not isinstance(manifest, dict):
        errors.append("workorder: malformed manifest (not a mapping)")
        return
    for top_key in manifest:
        if top_key != "goals":
            errors.append(
                f"workorder: manifest has unknown field {_clip_echo(str(top_key))!r}")
    goals_m = manifest.get("goals", {})
    if not isinstance(goals_m, dict):
        errors.append("workorder: malformed manifest goals (not a mapping)")
        return
    by_n = {d.n: d for d in drafts}
    for raw_key, spec in goals_m.items():
        try:
            n = int(str(raw_key))
        except (TypeError, ValueError):
            errors.append(
                "workorder: malformed manifest goal key "
                f"{_clip_echo(str(raw_key))!r}")
            continue
        if n not in by_n:
            errors.append(f"workorder: manifest references unknown goal {n}")
            continue
        if not isinstance(spec, dict):
            errors.append(f"workorder: malformed manifest entry for goal {n}")
            continue
        d = by_n[n]
        for fkey in spec:
            if fkey not in _MANIFEST_GOAL_FIELDS:
                errors.append(
                    "workorder: manifest has unknown field "
                    f"{_clip_echo(str(fkey))!r} for goal {n}")
        if "depends_on" in spec:
            mv = spec["depends_on"]
            if not isinstance(mv, list) or any(
                    not isinstance(v, int) or isinstance(v, bool) for v in mv):
                errors.append(
                    f"workorder: malformed manifest depends_on for goal {n}")
            else:
                if d.depends_on and sorted(d.depends_on) != sorted(mv):
                    errors.append(
                        f"goal {n}: manifest conflict on 'depends_on' (inline vs manifest)")
                else:
                    d.depends_on = list(mv)
        for fkey, attr in (("group", "group"), ("done_when", "done_when"),
                           ("artifact_file", "artifact_file")):
            if fkey in spec:
                mv = spec[fkey]
                if mv is not None and not isinstance(mv, str):
                    errors.append(
                        f"workorder: malformed manifest {fkey} for goal {n}")
                    continue
                current_val = getattr(d, attr)
                if current_val is not None and mv is not None and current_val != mv:
                    errors.append(
                        f"goal {n}: manifest conflict on {fkey!r} (inline vs manifest)")
                elif mv is not None:
                    setattr(d, attr, mv)
        if "deterministic" in spec:
            mv = spec["deterministic"]
            if not isinstance(mv, bool):
                errors.append(
                    f"workorder: malformed manifest deterministic for goal {n} "
                    f"(bool required)")
            else:
                if d.deterministic is not None and d.deterministic != mv:
                    errors.append(
                        f"goal {n}: manifest conflict on 'deterministic' "
                        f"(inline vs manifest)")
                else:
                    d.deterministic = mv


# ---------------------------------------------------------------------------
# Validation of parsed records (unknown fields rejected)
# ---------------------------------------------------------------------------

def _is_nonempty_str(v: Any) -> bool:
    return isinstance(v, str) and bool(v.strip())


def validate_parsed(pw: Any) -> Tuple[bool, List[str]]:
    """Validate a parsed work order against REQUIRED_FIELDS/ALLOWED_FIELDS.

    Accepts a TypedWorkOrder or a plain dict. Returns (True, []) or
    (False, [plain error strings]). No exceptions leak.
    """
    errors: List[str] = []
    try:
        record = pw.to_dict() if isinstance(pw, TypedWorkOrder) else pw
        if not isinstance(record, dict):
            return False, ["workorder: not a mapping"]
        _validate_typed_work_order(record, errors)
    except Exception as exc:  # never leak
        return False, [f"workorder: validator failure ({type(exc).__name__})"]
    return (len(errors) == 0), errors


def _validate_typed_work_order(record: Dict[str, Any], errors: List[str]) -> None:
    allowed = set(ALLOWED_FIELDS["typed-work-order"])
    for f in record:
        if f not in allowed:
            errors.append(
                f"workorder: unknown field {_clip_echo(str(f))!r}")
    for f in REQUIRED_FIELDS["typed-work-order"]:
        if f not in record:
            errors.append(f"workorder: missing field {f!r}")
    if errors:
        return

    if record["schema"] != SCHEMA_ID:
        errors.append(
            f"workorder: unknown schema {_clip_echo(str(record['schema']))!r}")
    if not isinstance(record["work_order_id"], str) or not _RE_WO_ID.match(
            record["work_order_id"]):
        errors.append(
            "workorder: malformed work_order_id "
            f"{_clip_echo(str(record['work_order_id']))!r}")
    obj = record["objective"]
    if not _is_nonempty_str(obj):
        errors.append("workorder: empty objective")
    elif len(obj) > OBJECTIVE_MAX_CHARS:
        errors.append(f"workorder: objective exceeds {OBJECTIVE_MAX_CHARS} chars")
    rules = record["development_rules"]
    if not isinstance(rules, list) or any(not _is_nonempty_str(r) for r in rules):
        errors.append("workorder: development_rules must be a list of non-empty strings")
    elif sum(len(r) for r in rules) > RULES_TOTAL_MAX_CHARS:
        errors.append(
            f"workorder: development rules exceed {RULES_TOTAL_MAX_CHARS} chars")
    if not isinstance(record["source_sha256"], str) or not _RE_SHA256.match(
            record["source_sha256"]):
        errors.append("workorder: malformed source_sha256")
    if not _is_nonempty_str(record["created_by"]):
        errors.append("workorder: empty created_by")
    if not isinstance(record["created_at"], str) or not _RE_RFC3339.match(
            record["created_at"]):
        errors.append("workorder: malformed created_at (RFC3339 UTC required)")
    mpc = record.get("max_provider_calls")
    if mpc is not None and (not _is_i64(mpc) or mpc < 1):
        errors.append(
            "workorder: max_provider_calls must be a positive integer or null")
    mdir = record.get("materialize_dir")
    if mdir is not None and (not isinstance(mdir, str) or not mdir.strip()
                             or mdir.startswith("/")
                             or ".." in mdir.split("/")):
        errors.append(
            "workorder: materialize_dir must be a relative path without '..'")

    goals = record["goals"]
    if not isinstance(goals, list) or not goals:
        errors.append("workorder: zero goals")
        return
    numbers: List[int] = []
    for g in goals:
        _validate_goal(g, errors)
        if isinstance(g, dict) and _is_i64(g.get("n", 0)) and g.get("n", 0) >= 1:
            numbers.append(g["n"])
    if numbers:
        if sorted(numbers) != list(range(1, len(numbers) + 1)):
            errors.append("workorder: goal numbering not contiguous from 1")
        numset = set(numbers)
        for g in goals:
            if not isinstance(g, dict):
                continue
            gtag = _goal_tag(g.get("n"))
            for dep in g.get("depends_on", []) or []:
                if dep == g.get("n"):
                    errors.append(f"{gtag} depends-on itself")
                elif dep not in numset:
                    errors.append(
                        f"{gtag} depends-on unknown goal {_clip_echo(str(dep))}")


def _validate_goal(g: Any, errors: List[str]) -> None:
    if not isinstance(g, dict):
        errors.append("workorder: goal is not a mapping")
        return
    allowed = set(ALLOWED_FIELDS["goal"])
    for f in g:
        if f not in allowed:
            errors.append(
                f"{_goal_tag(g.get('n', '?'))} unknown field {_clip_echo(str(f))!r}")
    for f in REQUIRED_FIELDS["goal"]:
        if f not in g:
            errors.append(f"{_goal_tag(g.get('n', '?'))} missing field {f!r}")
    n = g.get("n")
    tag = _goal_tag(n)
    if not _is_i64(n) or n < 1:
        errors.append(f"{tag} 'n' must be a positive i64")
    if not _is_nonempty_str(g.get("type")):
        errors.append(f"{tag} empty type")
    if not isinstance(g.get("title"), str):
        errors.append(f"{tag} title must be a string")
    body = g.get("body")
    if not isinstance(body, str):
        errors.append(f"{tag} body must be a string")
    elif len(body) > GOAL_BODY_MAX_CHARS:
        errors.append(f"{tag} body exceeds {GOAL_BODY_MAX_CHARS} chars")
    deps = g.get("depends_on")
    if not isinstance(deps, list) or any(not _is_i64(d) or d < 1 for d in deps):
        errors.append(f"{tag} depends_on must be a list of positive i64")
    for opt in ("group", "done_when"):
        v = g.get(opt)
        if v is not None and not isinstance(v, str):
            errors.append(f"{tag} {opt} must be a string or null")
    det = g.get("deterministic")
    if not isinstance(det, bool):
        errors.append(f"{tag} deterministic must be a bool")
    af = g.get("artifact_file")
    if af is not None and not isinstance(af, str):
        errors.append(f"{tag} artifact_file must be a string or null")
    if det is True and not af:
        errors.append(
            f"{tag} deterministic requires a non-empty artifact_file")
    if af and det is not True:
        errors.append(
            f"{tag} artifact_file without deterministic: true is meaningless")


# ---------------------------------------------------------------------------
# Tier validators (structural only -- no judgment)
# ---------------------------------------------------------------------------

def tier3_eligible(goal: Any) -> bool:
    """Structural Tier-3 eligibility: performable with supplied context alone.

    TRUE iff the goal has no Depends-On entries and no Group assignment.
    Related/dependent checks stay at Tier 2 -- this is a partitioning rule,
    not a judge.
    """
    g = goal.to_dict() if isinstance(goal, ParsedGoal) else goal
    if not isinstance(g, dict):
        return False
    return not g.get("depends_on") and g.get("group") is None


def validate_tiering(pw: Any) -> Tuple[bool, List[str]]:
    """Structural tiering preconditions on a parsed work order.

    Checks numbering integrity, depends-on resolution, and absence of
    self-dependencies -- the structural facts the Partition/Group ops rely on.
    """
    record = pw.to_dict() if isinstance(pw, TypedWorkOrder) else pw
    errors: List[str] = []
    try:
        if not isinstance(record, dict):
            return False, ["workorder: not a mapping"]
        goals = record.get("goals")
        if not isinstance(goals, list) or not goals:
            return False, ["workorder: zero goals"]
        numbers = [g["n"] for g in goals
                   if isinstance(g, dict) and _is_i64(g.get("n", 0))]
        if sorted(numbers) != list(range(1, len(numbers) + 1)):
            errors.append("workorder: goal numbering not contiguous from 1")
        numset = set(numbers)
        for g in goals:
            if not isinstance(g, dict):
                errors.append("workorder: goal is not a mapping")
                continue
            for dep in g.get("depends_on", []) or []:
                if dep == g.get("n"):
                    errors.append(f"{_goal_tag(g.get('n'))} depends-on itself")
                elif dep not in numset:
                    errors.append(
                        f"{_goal_tag(g.get('n'))} depends-on unknown goal "
                        f"{_clip_echo(str(dep))}")
    except Exception as exc:  # never leak
        return False, [f"workorder: validator failure ({type(exc).__name__})"]
    return (len(errors) == 0), errors


TIER_VALIDATORS = {
    "tier3_eligible": tier3_eligible,
    "validate_tiering": validate_tiering,
}


def canonical_json(pw: Any) -> str:
    """Byte-stable canonical JSON of a parsed work order."""
    record = pw.to_dict() if isinstance(pw, TypedWorkOrder) else pw
    return json.dumps(record, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False)
