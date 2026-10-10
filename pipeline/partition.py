"""PIPE-003 — Partition / Group ops + subdivision rule (lucidota-sched/1).

Deterministic structural operations over a parsed typed work order
(`lucidota-sched/1#typed-work-order`). No LLM, no semantic judgment.

Pinned function surface (SPEC/12-implementation-backlog.md §13, BATCH-1 TASK 2):
- maybe_subdivide(goal, gtype, constraints) -> list[goal]
- can_standalone(goal, pw) -> bool
- partition_checklist(pw) -> list[T3Assignment]
- group_related(pw, t3_units) -> list[T2Assignment]
- partition_hash(units, bundles) -> str

Governing rules (coded, not documented-aside):
- Each numbered goal is the DEFAULT unit of work.
- maybe_subdivide splits a goal ONLY when gtype.subdivisible is true.
  A non-subdivisible oversized goal stays ONE unit; the oversize is reported
  on the assignment, never silently truncated.
- can_standalone is the structural partitioning rule: TRUE iff the goal's
  Depends-On is empty AND every context_ref resolves from work-order-supplied
  context AND the goal has no Group. Related/dependent goals stay at Tier 2,
  never forced to Tier 3.
- Assignments are `lucidota-sched/1#worker-assignment-envelope` records
  (tier 3 = unit_id "t3-…", tier 2 = bundle_id "t2-…"). Unit/bundle ids are
  content-derived (sha256) so repeated runs are bit-identical.

Goal dict shape (brief §13 concrete profile):
  {"n": int, "type": str, "title": str, "body": str,
   "depends_on": [int], "group": str|None, "done_when": str|None}
  plus optional "context_refs": [str] (read by can_standalone) and, for
  sub-goals produced here, "goal_ref" ("N.a") and "sub_sha256" (hash pin).

Context-resolution rule (structural, documented): a context_ref resolves iff
it is "objective", "development_rules", or names a goal number present in the
work order ("goal:N" or "N"). Anything else does not resolve.

Cycle note: Depends-On cycle detection belongs to the parser (PIPE-002 lane);
these functions never recurse over depends_on, so a cyclic graph cannot hang
them — cyclic goals simply fail can_standalone and land in Tier 2.
"""

from __future__ import annotations

import hashlib
import json
import re

try:  # package import (pipeline.partition)
    from .goaltypes import GoalType
    from .goaltypes import get as _default_get_type
    from .prompts import DEFAULT_PROMPT_ID
    from .prompts import pin as _pin_prompt
except ImportError:  # top-level import (tests run inside pipeline/)
    from goaltypes import GoalType
    from goaltypes import get as _default_get_type
    from prompts import DEFAULT_PROMPT_ID
    from prompts import pin as _pin_prompt


SCHEMA_ASSIGNMENT = "lucidota-sched/1#worker-assignment-envelope"

_I64_MIN = -(2 ** 63)
_I64_MAX = 2 ** 63 - 1

_CONTEXT_REF_RE = re.compile(r"^(?:goal:)?(\d+)$")


def _goals_list(pw: dict) -> list:
    """Fail-closed goals extraction (red-team 9B): the partition entry
    points assume a validated work order, but a non-list goals (or
    non-dict entries, or a non-dict pw) must raise a plain ValueError,
    never a raw AttributeError from .get on a str."""
    if not isinstance(pw, dict):
        raise ValueError(
            f"partition: work order must be a dict, "
            f"got {type(pw).__name__}")
    goals = pw.get("goals") or []
    if not isinstance(goals, list):
        raise ValueError(
            f"partition: goals must be a list, "
            f"got {type(goals).__name__}")
    for g in goals:
        if not isinstance(g, dict):
            raise ValueError(
                f"partition: goal entry must be a dict, "
                f"got {type(g).__name__}")
    return goals


# ---
# Small deterministic primitives
# ---

def _check_i64(name: str, value: int) -> int:
    """XIMPL-2 guard: integer fields are signed 64-bit only."""
    if not isinstance(value, int) or isinstance(value, bool):
        raise ValueError(f"{name} must be an i64 integer, got {type(value).__name__}")
    if not (_I64_MIN <= value <= _I64_MAX):
        raise ValueError(f"{name}={value} outside i64 range (XIMPL-2 guard)")
    return value


def estimate_tokens(text: str) -> int:
    """Deterministic ceiling token estimator: 1 token per 4 UTF-8 bytes.

    This is NOT a model tokenizer — it is a structural heuristic for the
    subdivision rule, conservative by construction. Never presented as a
    measured provider value.
    """
    return max(1, (len(text.encode("utf-8")) + 3) // 4)


def _goal_size(goal: dict, constraints: dict) -> tuple[int, str, int | None]:
    """(size, unit, limit) for the goal body under the given constraints."""
    body = goal.get("body") or ""
    max_bytes = constraints.get("max_input_bytes")
    if max_bytes is not None:
        return len(body.encode("utf-8")), "bytes", int(max_bytes)
    max_tokens = constraints.get("max_input_tokens")
    if max_tokens is not None:
        return estimate_tokens(body), "tokens", int(max_tokens)
    return 0, "unbounded", None


def _sub_label(i: int) -> str:
    """0 -> 'a', 25 -> 'z', 26 -> 'aa'. Deterministic sub-goal labels."""
    s = ""
    i += 1
    while i:
        i, r = divmod(i - 1, 26)
        s = chr(97 + r) + s
    return s


def _hard_slice(text: str, budget_bytes: int) -> list[str]:
    """Losslessly slice text into pieces of at most budget_bytes UTF-8 bytes."""
    pieces: list[str] = []
    cur: list[str] = []
    cur_len = 0
    for ch in text:
        bl = len(ch.encode("utf-8"))
        if cur and cur_len + bl > budget_bytes:
            pieces.append("".join(cur))
            cur, cur_len = [], 0
        cur.append(ch)
        cur_len += bl
    if cur:
        pieces.append("".join(cur))
    return pieces


def _split_bounded(text: str, limit: int, unit: str) -> list[str]:
    """Split text into chunks of at most `limit` (unit: bytes|tokens).

    Paragraph boundaries (blank lines) are preferred; a single paragraph
    larger than the limit is hard-sliced. Deterministic, lossless.
    """
    size_fn = (lambda s: len(s.encode("utf-8"))) if unit == "bytes" else estimate_tokens
    paras = [p.strip() for p in re.split(r"\n[ \t]*\n", text) if p.strip()]
    if not paras:
        return [text] if text else []
    chunks: list[str] = []
    cur: list[str] = []
    cur_size = 0
    for para in paras:
        pieces = (
            _hard_slice(para, limit if unit == "bytes" else limit * 4)
            if size_fn(para) > limit
            else [para]
        )
        for piece in pieces:
            s = size_fn(piece)
            if cur and cur_size + s > limit:
                chunks.append("\n\n".join(cur))
                cur, cur_size = [], 0
            cur.append(piece)
            cur_size += s
    if cur:
        chunks.append("\n\n".join(cur))
    return chunks or [text]


# ---
# Goal-type resolution (work-order manifest first, registry second, atomic last)
# ---

def _resolve_goal_type(pw: dict, type_id: str) -> GoalType:
    """Resolve a goal type: manifest registry -> module registry -> atomic.

    A goal whose type is absent everywhere is atomic (fail closed, §18):
    subdivision is never permitted by default. A non-string type_id is
    absent everywhere by construction (C14-001: unhashable ids raised a
    raw TypeError out of the registry lookup).
    """
    if not isinstance(type_id, str) or not type_id:
        return GoalType(
            type_id=str(type_id),
            subdivisible=False,
            description="non-string type: atomic (fail closed)",
        )
    manifest = (pw.get("manifest") or {}) if isinstance(pw, dict) else {}
    entries = manifest.get("goal_type_registry") or []
    if not isinstance(entries, list):
        entries = []
    for entry in entries:
        if not isinstance(entry, dict):
            continue
        if entry.get("goal_type") == type_id:
            return GoalType(
                type_id=type_id,
                # Only a real True permits subdivision: "false", 1 or
                # None must never enable it (fail closed).
                subdivisible=entry.get("subdivision_permitted") is True,
                description="declared in work-order manifest",
            )
    try:
        return _default_get_type(type_id)
    except KeyError:
        return GoalType(
            type_id=type_id,
            subdivisible=False,
            description="undeclared type: atomic (fail closed)",
        )


def _partition_constraints(pw: dict) -> dict:
    """Subdivision limits live in manifest.metadata.partition_constraints."""
    manifest = pw.get("manifest") or {}
    metadata = manifest.get("metadata") or {}
    return dict(metadata.get("partition_constraints") or {})


# ---
# Prompt pin (PIPE-001 wiring)
# ---

def _pinned_default_prompt_ref() -> dict:
    """The registry-pinned default prompt as a (prompt_id, version, sha256) pin.

    Distributed to every T3 assignment; the worker resolves the text from
    the prompts registry (prompts.py), which never authors prompt content.
    """
    version, sha256 = _pin_prompt(DEFAULT_PROMPT_ID)
    return {
        "prompt_id": DEFAULT_PROMPT_ID,
        "version": version,
        "sha256": sha256,
    }


# ---
# maybe_subdivide — the subdivision-permission rule
# ---

def maybe_subdivide(goal: dict, gtype: GoalType, constraints: dict) -> list[dict]:
    """Split a goal ONLY if gtype.subdivisible is true.

    Deterministic: when the goal body exceeds the constraint, split on
    paragraph boundaries into numbered sub-goals N.a, N.b, ... (stable order,
    each hash-pinned via sub_sha256). Non-subdivisible or under-limit goals
    are returned unchanged as a single-element list.
    """
    constraints = constraints or {}
    if not gtype.subdivisible:
        return [goal]
    size, unit, limit = _goal_size(goal, constraints)
    if limit is None or size <= limit:
        return [goal]
    body = goal.get("body") or ""
    chunks = _split_bounded(body, limit, unit)
    if len(chunks) <= 1:
        return [goal]
    n = goal.get("n")
    subs: list[dict] = []
    for i, chunk in enumerate(chunks):
        sub = dict(goal)
        sub["body"] = chunk
        sub["goal_ref"] = f"{n}.{_sub_label(i)}"
        core = {k: sub[k] for k in sorted(sub) if k != "sub_sha256"}
        sub["sub_sha256"] = hashlib.sha256(
            json.dumps(core, sort_keys=True, separators=(",", ":"),
                       ensure_ascii=False).encode("utf-8")
        ).hexdigest()
        subs.append(sub)
    return subs


# ---
# can_standalone — the structural partitioning rule
# ---

def _context_ref_resolves(ref: str, goal_numbers: set[int]) -> bool:
    """A context_ref resolves iff it names work-order-supplied context."""
    ref = str(ref).strip()
    if ref in ("objective", "development_rules"):
        return True
    m = _CONTEXT_REF_RE.match(ref)
    if not m:
        return False
    digits = m.group(1)
    if len(digits) > 19:
        # i64 digit guard: int() on a >4300-digit string raises ValueError;
        # an unresolvable ref fails closed (never escapes can_standalone).
        return False
    return int(digits) in goal_numbers


def can_standalone(goal: dict, pw: dict) -> bool:
    """TRUE iff the goal is performable with supplied context alone.

    Structural rule, no judgment: Depends-On empty AND every context_ref
    resolves from work-order-supplied context AND no Group assignment.
    """
    if goal.get("depends_on"):
        return False
    if goal.get("group"):
        return False
    refs = goal.get("context_refs") or []
    goal_numbers = {g.get("n") for g in (pw.get("goals") or [])}
    return all(_context_ref_resolves(r, goal_numbers) for r in refs)


# ---
# partition_checklist — Partition op: standalone (sub-)goals -> Tier 3 units
# ---

def _t3_assignment(pw: dict, goal: dict, goal_ref: str, constraints: dict) -> dict:
    work_order_id = pw.get("work_order_id") or ""
    n = _check_i64("goal_n", goal.get("n"))
    unit_id = "t3-" + hashlib.sha256(
        f"{work_order_id}|{goal_ref}".encode("utf-8")
    ).hexdigest()[:12]
    body = goal.get("body") or ""
    done_when = goal.get("done_when")
    assignment = {
        "schema": SCHEMA_ASSIGNMENT,
        "unit_id": unit_id,
        "tier": 3,
        "work_order_id": work_order_id,
        "goal_n": n,
        "goal_ref": goal_ref,
        "inputs": {
            "title": goal.get("title"),
            "body": body,
            "context_refs": list(goal.get("context_refs") or []),
        },
        "output": {"completion_command": done_when},
        "completion": done_when,
        # MED 2026-10-10: deterministic units skip the provider adapter;
        # the driver reads the operator-authored artifact from artifact_file.
        "deterministic": bool(goal.get("deterministic")),
        "artifact_file": goal.get("artifact_file"),
        # Pinned by PIPE-001 (prompts registry): the default tier-rules
        # prompt, distributed to the worker as (prompt_id, version, sha256).
        "prompt_ref": _pinned_default_prompt_ref(),
    }
    size, unit, limit = _goal_size(goal, constraints)
    if limit is not None and size > limit:
        # Oversize is REPORTED on the assignment, never silently truncated.
        assignment["oversize"] = {
            "reported": True,
            "input_size": size,
            "size_unit": unit,
            "limit": limit,
        }
    return assignment


def partition_checklist(pw: dict) -> list[dict]:
    """Partition op: every standalone (sub-)goal becomes a Tier 3 unit.

    Deterministic: same parsed work order -> same units, same ids.
    """
    goals = _goals_list(pw)
    constraints = _partition_constraints(pw)
    units: list[dict] = []
    for goal in goals:
        gtype = _resolve_goal_type(pw, goal.get("type") or "generic")
        for sub in maybe_subdivide(goal, gtype, constraints):
            if can_standalone(sub, pw):
                ref = sub.get("goal_ref") or str(sub.get("n"))
                units.append(_t3_assignment(pw, sub, ref, constraints))
    units.sort(key=lambda u: (u["goal_n"], u["goal_ref"]))
    return units


# ---
# group_related — Group op: related goals -> Tier 2 bundles
# ---

def _t2_bundle(
    pw: dict,
    group_id: str | None,
    subs: list[dict],
    t3_by_n: dict[int, list[str]],
) -> dict:
    work_order_id = pw.get("work_order_id") or ""
    ns = sorted({_check_i64("goal_n", s.get("n")) for s in subs})
    if group_id:
        bid_src = f"{work_order_id}|group:{group_id}|ns:{','.join(map(str, ns))}"
    else:
        # Red-team 9B: singleton bundles of a SUBDIVIDED goal must not
        # share one id. Subs carry goal_ref ("N.a"); fall back to n for
        # undivided goals (keeps their historical ids stable).
        refs = sorted({str(s.get("goal_ref") or s.get("n")) for s in subs})
        bid_src = f"{work_order_id}|single:{','.join(refs)}"
    result_refs: set[str] = set()
    for sub in subs:
        for dep in sub.get("depends_on") or []:
            result_refs.update(t3_by_n.get(dep, []))
    shared = sorted({r for sub in subs for r in (sub.get("context_refs") or [])})
    done_whens = [s.get("done_when") for s in subs if s.get("done_when")]
    completion = (
        "; ".join(done_whens)
        if done_whens
        else "group output produced when every member item is consumed"
    )
    return {
        "schema": SCHEMA_ASSIGNMENT,
        "bundle_id": "t2-"
        + hashlib.sha256(bid_src.encode("utf-8")).hexdigest()[:12],
        "tier": 2,
        "work_order_id": work_order_id,
        "group_id": group_id,
        "goal_ns": ns,
        "t3_result_refs": sorted(result_refs),
        "shared_context_refs": shared,
        "completion": completion,
    }


def group_related(pw: dict, t3_units: list[dict]) -> list[dict]:
    """Group op: goals sharing a group id -> one Tier 2 bundle.

    Non-standalone ungrouped goals -> singleton Tier 2 bundles.
    Bundles record t3_result_refs (T3 units their depends_on resolve to),
    depends_on_bundles (other T2 bundles their members' depends_on resolve
    to -- used by schedule_order for inter-bundle ordering), and
    shared_context_refs. Deterministic.
    """
    goals = _goals_list(pw)
    constraints = _partition_constraints(pw)
    t3_by_n: dict[int, list[str]] = {}
    for unit in t3_units:
        t3_by_n.setdefault(unit["goal_n"], []).append(unit["unit_id"])

    members: list[dict] = []
    for goal in goals:
        gtype = _resolve_goal_type(pw, goal.get("type") or "generic")
        for sub in maybe_subdivide(goal, gtype, constraints):
            if not can_standalone(sub, pw):
                members.append(sub)

    bundles: list[dict] = []
    by_group: dict[str, list[dict]] = {}
    for sub in members:
        if sub.get("group"):
            by_group.setdefault(sub["group"], []).append(sub)
    for gid in sorted(by_group):
        bundles.append(_t2_bundle(pw, gid, by_group[gid], t3_by_n))

    singles = sorted(
        (s for s in members if not s.get("group")),
        key=lambda s: (s.get("n"), s.get("goal_ref") or ""),
    )
    for sub in singles:
        bundles.append(_t2_bundle(pw, None, [sub], t3_by_n))

    # Inter-bundle ordering: a bundle whose members depend on goals that live
    # in ANOTHER bundle records those bundle ids. schedule_order (allocate.py)
    # blocks the bundle until each depended-on bundle's t3_result_refs are
    # terminal. Deps resolving to T3 units are already in t3_result_refs;
    # self-deps are excluded. Deterministic: bundle ids are content-derived,
    # output is sorted.
    deps_by_n: dict[int, set[int]] = {}
    for sub in members:
        n = sub.get("n")
        if isinstance(n, int) and not isinstance(n, bool):
            deps_by_n.setdefault(n, set()).update(
                d for d in (sub.get("depends_on") or [])
                if isinstance(d, int) and not isinstance(d, bool)
            )
    bundle_by_n: dict[int, str] = {}
    for b in bundles:
        for n in b["goal_ns"]:
            bundle_by_n[n] = b["bundle_id"]
    for b in bundles:
        dep_bids: set[str] = set()
        for n in b["goal_ns"]:
            for dep in deps_by_n.get(n, ()):
                bid = bundle_by_n.get(dep)
                if bid is not None and bid != b["bundle_id"]:
                    dep_bids.add(bid)
        b["depends_on_bundles"] = sorted(dep_bids)

    # Dangling-dependency guard: every member depends_on target must resolve
    # to a T3 unit or to another bundle. A target that resolves to neither is
    # a deleted/unknown goal (or a stale t3_units list): silently dropping the
    # edge is the inert-gate class — the T2 check would run and could pass
    # without the dependency's evidence. Fail-closed, deterministically, at
    # the partition layer. Parser-valid input never trips this: the parser
    # rejects depends-on-unknown-goal, and every goal's sub-goals are
    # uniformly standalone (T3) or uniformly bundled, so each target lands in
    # t3_by_n or bundle_by_n.
    for sub in members:
        for dep in sub.get("depends_on") or []:
            if isinstance(dep, bool) or not isinstance(dep, int):
                raise ValueError(
                    "group_related: depends_on entries must be i64 ints, "
                    f"got {dep!r}")
    dangling: dict[str, list[int]] = {}
    for b in bundles:
        bad = sorted({dep for n in b["goal_ns"] for dep in deps_by_n.get(n, ())
                      if dep not in t3_by_n and dep not in bundle_by_n})
        if bad:
            dangling[b["bundle_id"]] = bad
    if dangling:
        raise ValueError(
            "group_related: depends_on targets resolve to no T3 unit or "
            f"bundle (dangling): {dangling}")
    return bundles


# ---
# partition_hash — determinism pin
# ---

def partition_hash(units: list[dict], bundles: list[dict]) -> str:
    """sha256 over the canonical JSON of units + bundles. Stable across runs."""
    canonical = json.dumps(
        {
            "units": sorted(units, key=lambda u: u["unit_id"]),
            "bundles": sorted(bundles, key=lambda b: b["bundle_id"]),
        },
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()
