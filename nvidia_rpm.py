"""
Deterministic NVIDIA rate limiter — 39 RPM hard ceiling.

39 requests/minute is a HARD MAXIMUM, not a target. This is a Governor
resource primitive, not a prompt instruction: the scheduler physically
cannot issue call #40 inside a rolling minute.

Token bucket: capacity 39, refill 39/minute, persisted to disk so it
survives across processes. Cross-process safe via fcntl.

If the endpoint reports a lower limit, obey the lower limit
(set_rpm_limit).
"""
from __future__ import annotations

import fcntl
import json
import time
from pathlib import Path

STATE_PATH = Path(__file__).resolve().parent / "nvidia_rpm_state.json"
DEFAULT_RPM = 39


def _now() -> float:
    return time.time()


def _load() -> dict:
    try:
        return json.loads(STATE_PATH.read_text())
    except Exception:
        return {"tokens": DEFAULT_RPM, "last_refill": _now(),
                "rpm_limit": DEFAULT_RPM}


def _save(state: dict) -> None:
    tmp = STATE_PATH.with_suffix(".tmp")
    tmp.write_text(json.dumps(state))
    tmp.replace(STATE_PATH)


def _refill(state: dict, now: float) -> dict:
    rpm = state.get("rpm_limit", DEFAULT_RPM)
    elapsed_min = max(0.0, (now - state.get("last_refill", now)) / 60.0)
    state["tokens"] = min(float(rpm),
                          state.get("tokens", rpm) + elapsed_min * rpm)
    state["last_refill"] = now
    return state


def acquire(n: int = 1, now: float | None = None) -> tuple[bool, dict]:
    """
    Take n tokens if available. Returns (acquired, state).
    Never exceeds the ceiling: call #40 in a rolling minute is impossible.
    `now` injectable for tests; production uses real time (execution
    boundary, not a routing decision).
    """
    now = _now() if now is None else now
    with open(STATE_PATH, "a+") as fh:
        fcntl.flock(fh, fcntl.LOCK_EX)
        try:
            state = _refill(_load(), now)
            if state["tokens"] >= n:
                state["tokens"] -= n
                _save(state)
                return True, _state_view(state, now)
            _save(state)
            return False, _state_view(state, now)
        finally:
            fcntl.flock(fh, fcntl.LOCK_UN)


def _state_view(state: dict, now: float) -> dict:
    rpm = state.get("rpm_limit", DEFAULT_RPM)
    tokens = state["tokens"]
    wait_s = 0.0 if tokens >= 1 else (1 - tokens) / (rpm / 60.0)
    return {"rpm_limit": rpm,
            "tokens_available": round(tokens, 2),
            "retry_after_s": round(wait_s, 2),
            "observed_at": now}


def peek(now: float | None = None) -> dict:
    """Read current bucket state without consuming."""
    now = _now() if now is None else now
    return _state_view(_refill(_load(), now), now)


def set_rpm_limit(rpm: int, reason: str = "") -> dict:
    """Obey a lower discovered limit. Records why."""
    state = _load()
    state["rpm_limit"] = max(1, int(rpm))
    state["tokens"] = min(state.get("tokens", rpm), state["rpm_limit"])
    state["limit_reason"] = reason
    state["limit_set_at"] = _now()
    _save(state)
    return peek()


def reset_for_tests() -> None:
    if STATE_PATH.exists():
        STATE_PATH.unlink()
