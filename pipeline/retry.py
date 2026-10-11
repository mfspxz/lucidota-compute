# DEPRECATED (2026-10-10, rust-audit converter B): ported to Rust at
# ~/workspace/rust-audit/rs-compute/src/bin/retry-rs.rs — 9 Rust unit tests
# green, 257 differential cases byte-identical vs this module.
# ARCHIVED, not deleted: this file still runs unchanged. Do not modify;
# fix the Rust port instead. See ~/workspace/rust-audit/RUST-AUDIT.md.
"""PIPE-009 — fixed retry rules for the compute pipeline.

Deterministic, per-class, tier-aware retry policy. No timers, no
heuristics, no provider calls: given a classified failure, an attempt
number, and a tier, the outcome is a pure function.

Failure vocabulary (closed): the pipeline's short names map 1:1 onto the
worker.js failure taxonomy (~/workspace/exchange/worker.js —
"distinct failures are never collapsed into 'failed'"):

    RETRYABLE            <-> RETRYABLE_FAILURE   (timeout, network, server error, unknown)
    PERMANENT            <-> PERMANENT_FAILURE   (bad response: deterministic, will not change)
    POLICY               <-> POLICY_FAILURE      (policy blocked: needs human/policy change)
    AUTH                 <-> AUTH_FAILURE        (auth error: credential problem)
    QUOTA                <-> QUOTA_FAILURE       (rate limited: quota replenishes)
    CAPABILITY           <-> CAPABILITY_FAILURE  (no adapter: worker cannot do this)
    PROVIDER             <-> PROVIDER_FAILURE    (provider outage: evidence about the provider)
    VERIFICATION_FAILURE <-> VERIFICATION_FAILURE (checks failed: repair is a new attempt)

Actions (closed): the ONLY outcomes next_action() can return.
    retry_at_tail — requeue at the queue TAIL, never head-of-line
    dead_letter   — exhausted or untriagable: write to dead-letter.jsonl
    blocked       — needs a human/policy decision; never silently retried
    failed        — terminal, deterministic failure; no retry

Terminal states for tasks: done | failed | blocked | dead_letter |
explicitly_unresolved. Liveness comes from bounded attempts
(MAX_ATTEMPTS): every task terminates.

Tier rule: a TIER-1 (kit) failure -> blocked, ALWAYS. Never silently
re-run the full-context developer; a failed integration is a
human-visible event. T2/T3 follow the standard per-class table.

Dead-letter path: ~/workspace/compute/pipeline/dead-letter.jsonl
(correction recorded here and in the commit message: the backlog text
said pipeline-dead-letter.jsonl — the pipeline-local path is used).
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Tuple

# ---------------------------------------------------------------------------
# Closed vocabularies
# ---------------------------------------------------------------------------

FAILURE_CLASSES: Tuple[str, ...] = (
    "RETRYABLE",
    "PERMANENT",
    "POLICY",
    "AUTH",
    "QUOTA",
    "CAPABILITY",
    "PROVIDER",
    "VERIFICATION_FAILURE",
)

# Pipeline short name -> worker.js taxonomy name (1:1, never collapsed).
WORKER_TAXONOMY: Dict[str, str] = {
    "RETRYABLE": "RETRYABLE_FAILURE",
    "PERMANENT": "PERMANENT_FAILURE",
    "POLICY": "POLICY_FAILURE",
    "AUTH": "AUTH_FAILURE",
    "QUOTA": "QUOTA_FAILURE",
    "CAPABILITY": "CAPABILITY_FAILURE",
    "PROVIDER": "PROVIDER_FAILURE",
    "VERIFICATION_FAILURE": "VERIFICATION_FAILURE",
}

ACTIONS: Tuple[str, ...] = (
    "retry_at_tail",
    "dead_letter",
    "blocked",
    "failed",
)

TIERS: Tuple[int, ...] = (1, 2, 3)

TERMINAL_STATES: Tuple[str, ...] = (
    "done",
    "failed",
    "blocked",
    "dead_letter",
    "explicitly_unresolved",
)

MAX_ATTEMPTS = 5

DEAD_LETTER_PATH = Path(__file__).resolve().parent / "dead-letter.jsonl"


# ---------------------------------------------------------------------------
# Per-class policy table (deterministic; seconds of backoff before the
# next attempt, indexed by the failed attempt number 1..MAX_ATTEMPTS-1)
# ---------------------------------------------------------------------------

# retryable? — does the class ever get another attempt
# backoff   — deterministic delay (s) before attempts 2..5
# exhausted — action when the class is still failing at MAX_ATTEMPTS
_CLASS_POLICY: Dict[str, Dict[str, object]] = {
    # Transient: retry with backoff; exhaustion -> human triage.
    "RETRYABLE":            {"retryable": True,
                             "backoff": (30, 60, 120, 240),
                             "exhausted": "dead_letter"},
    # Quota replenishes: longer backoff than RETRYABLE.
    "QUOTA":                {"retryable": True,
                             "backoff": (300, 900, 1800, 3600),
                             "exhausted": "dead_letter"},
    # Provider outage: evidence about the provider, not the workload.
    "PROVIDER":             {"retryable": True,
                             "backoff": (60, 180, 600, 1800),
                             "exhausted": "dead_letter"},
    # Checks failed: repair is a NEW attempt (no delay), exhaustion -> triage.
    "VERIFICATION_FAILURE": {"retryable": True,
                             "backoff": (0, 0, 0, 0),
                             "exhausted": "dead_letter"},
    # Deterministic: retrying cannot change the outcome.
    "PERMANENT":            {"retryable": False,
                             "backoff": (0, 0, 0, 0),
                             "exhausted": "failed",
                             "immediate": "failed"},
    # Routing problem: this worker cannot do it; needs triage, not retry.
    "CAPABILITY":           {"retryable": False,
                             "backoff": (0, 0, 0, 0),
                             "exhausted": "dead_letter",
                             "immediate": "dead_letter"},
    # Human/policy decisions: never auto-retried.
    "POLICY":               {"retryable": False,
                             "backoff": (0, 0, 0, 0),
                             "exhausted": "blocked",
                             "immediate": "blocked"},
    "AUTH":                 {"retryable": False,
                             "backoff": (0, 0, 0, 0),
                             "exhausted": "blocked",
                             "immediate": "blocked"},
}


def _check_args(failure_class: str, attempt: int, tier: int) -> None:
    if failure_class not in FAILURE_CLASSES:
        raise ValueError(
            f"failure_class {failure_class!r} not in closed vocabulary "
            f"{FAILURE_CLASSES} — fail closed; the driver maps this to "
            "explicitly_unresolved")
    if not isinstance(attempt, int) or isinstance(attempt, bool) \
            or attempt < 1:
        raise ValueError(f"attempt: positive int required, got {attempt!r}")
    if tier not in TIERS:
        raise ValueError(f"tier: {tier!r} not in {TIERS} (no fourth tier)")


# ---------------------------------------------------------------------------
# next_action
# ---------------------------------------------------------------------------

def next_action(failure_class: str, attempt: int, tier: int) -> str:
    """Decide what happens after attempt `attempt` failed.

    Returns one of ACTIONS. Pure function: no clock, no IO, no providers.
    attempt is the 1-based number of the attempt that JUST FAILED.

    Rules:
      - tier 1 failure -> "blocked" always (never auto-retry the
        full-context developer).
      - non-retryable classes (PERMANENT/POLICY/AUTH/CAPABILITY) ->
        their immediate terminal action on the FIRST failure.
      - retryable classes -> "retry_at_tail" while attempt < MAX_ATTEMPTS,
        the class's exhausted action at MAX_ATTEMPTS.
    """
    _check_args(failure_class, attempt, tier)
    if tier == 1:
        return "blocked"
    policy = _CLASS_POLICY[failure_class]
    if not policy["retryable"]:
        return policy["immediate"]  # type: ignore[index]
    if attempt < MAX_ATTEMPTS:
        return "retry_at_tail"
    return policy["exhausted"]  # type: ignore[index]


def backoff_for(failure_class: str, attempt: int, tier: int = 3) -> int:
    """Deterministic backoff (seconds) before the retry of `attempt`.

    attempt is the failed attempt number (1..MAX_ATTEMPTS-1); the delay
    precedes attempt+1. Tier-1 and non-retryable classes have no retry,
    so their backoff is 0 by definition. Pure function."""
    _check_args(failure_class, attempt, tier)
    if tier == 1 or attempt >= MAX_ATTEMPTS:
        return 0
    return _CLASS_POLICY[failure_class]["backoff"][attempt - 1]  # type: ignore[index]


# ---------------------------------------------------------------------------
# Dead-letter path
# ---------------------------------------------------------------------------

def write_dead_letter(task_id: str, tier: int, failure_class: str,
                      attempts: int, reason: str,
                      path: Path | str = DEAD_LETTER_PATH,
                      ts: str = "") -> dict:
    """Append one canonical JSON line to the dead-letter file.

    Returns the record as written. `ts` is injectable for deterministic
    tests; defaults to current UTC."""
    if failure_class not in FAILURE_CLASSES:
        raise ValueError(f"failure_class {failure_class!r} not in {FAILURE_CLASSES}")
    if tier not in TIERS:
        raise ValueError(f"tier {tier!r} not in {TIERS}")
    if not ts:
        ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    record = {
        "task_id": task_id,
        "tier": tier,
        "failure_class": failure_class,
        "worker_taxonomy": WORKER_TAXONOMY[failure_class],
        "attempts": attempts,
        "max_attempts": MAX_ATTEMPTS,
        "terminal": "dead_letter",
        "reason": reason,
        "ts": ts,
    }
    p = Path(path)
    with open(p, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, sort_keys=True, separators=(",", ":"),
                           ensure_ascii=False) + "\n")
    return record


def read_dead_letters(path: Path | str = DEAD_LETTER_PATH) -> list[dict]:
    """Strict read of a dead-letter file (invalid line -> raise)."""
    p = Path(path)
    if not p.exists():
        return []
    letters = []
    for ln, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
        t = line.strip()
        if not t:
            continue
        try:
            v = json.loads(t)
        except Exception as ex:
            raise ValueError(f"dead letters line {ln}: invalid JSON: {ex}")
        if not isinstance(v, dict):
            raise ValueError(f"dead letters line {ln}: object required")
        letters.append(v)
    return letters
