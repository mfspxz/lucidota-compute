# NOTE (2026-12-24, wave4-8): the Python module is still the live path
# (adapters/gemini.py imports it), so the row-234 limiter fix lands
# here, mirroring compute/nvidia_rpm.py. The Rust port at
# ~/workspace/rust-audit/rs-compute/src/bin/gemini-rpm-rs.rs is now
# STALE (old token bucket) until re-ported; do not trust its
# differential claim against this file.
"""
Deterministic Gemini rate limiter — 10 RPM hard ceiling, strict
rolling window (row 234 mirror, 2026-12-24).

Measured 2026-10-08: 5 rapid sequential calls to gemini-3.8-flash
(2s spacing) -> 4x HTTP 200, 5th -> HTTP 503 (model overloaded).
The nominal free-tier 15 RPM is NOT what the wire demonstrated, so
the ceiling is set conservatively at 10. If the endpoint reports a
lower limit, obey the lower limit (set_rpm_limit).

Mechanism: sliding-window event log (same as nvidia_rpm.py). A call
is admitted only if fewer than `rpm_limit` events fall in
(now-60, now]; burst+refill inside one rolling minute is impossible
by construction. This replaces the old token bucket.

Fail-closed rules:
  - Corrupt / unparseable / wrong-shape state DENIES (never resets
    to a full allowance). Only an absent state file starts fresh;
    deleting it is an operator reset, by design and on the record.
  - Clock rewind grants nothing: effective now is max(wall clock,
    last persisted timestamp, newest event).
  - All read-modify-write runs under one dedicated lock file that
    is never replaced. Writes are tmp + fsync + rename + dir fsync.
  - Legacy token-bucket state migrates conservatively: spent tokens
    become events at last_refill (over-counts, never under).
"""
from __future__ import annotations

import fcntl
import json
import math
import os
import time
from pathlib import Path

STATE_PATH = Path(__file__).resolve().parent / "gemini_rpm_state.json"
LOCK_PATH = STATE_PATH.with_name(STATE_PATH.name + ".lock")
DEFAULT_RPM = 10
WINDOW_S = 60.0


class CorruptState(RuntimeError):
    """Persisted limiter state exists but cannot be trusted. Deny."""


def _now() -> float:
    return time.time()


def _locked():
    fh = open(LOCK_PATH, "a+")
    fcntl.flock(fh, fcntl.LOCK_EX)
    return fh


def _fresh() -> dict:
    return {"version": 2, "rpm_limit": DEFAULT_RPM, "events": [],
            "last_seen": 0.0}


def _is_num(x) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool) \
        and math.isfinite(x)


def _load() -> dict:
    """Load state. Absent file -> fresh. Anything else untrusted ->
    CorruptState (fail closed; the caller denies)."""
    try:
        raw = STATE_PATH.read_text()
    except FileNotFoundError:
        return _fresh()
    except OSError as e:
        raise CorruptState(f"state unreadable: {e}") from e
    try:
        state = json.loads(raw)
    except Exception as e:
        raise CorruptState(f"state unparseable: {e}") from e
    if not isinstance(state, dict):
        raise CorruptState("state is not an object")
    if state.get("version") == 2:
        rpm = state.get("rpm_limit")
        events = state.get("events")
        last_seen = state.get("last_seen", 0.0)
        if not (isinstance(rpm, int) and not isinstance(rpm, bool)
                and 1 <= rpm <= DEFAULT_RPM):
            raise CorruptState("bad rpm_limit")
        if not (isinstance(events, list)
                and all(_is_num(e) for e in events)):
            raise CorruptState("bad events")
        if not _is_num(last_seen):
            raise CorruptState("bad last_seen")
        state["events"] = sorted(float(e) for e in events)
        state["last_seen"] = float(last_seen)
        return state
    # Legacy token-bucket shape: migrate conservatively or deny.
    if {"tokens", "last_refill", "rpm_limit"} <= set(state):
        rpm, tokens, last = (state["rpm_limit"], state["tokens"],
                             state["last_refill"])
        if not (isinstance(rpm, int) and not isinstance(rpm, bool)
                and 1 <= rpm <= DEFAULT_RPM and _is_num(tokens) and _is_num(last)
                and 0 <= tokens <= rpm):
            raise CorruptState("bad legacy state")
        spent = math.ceil(rpm - tokens)
        return {"version": 2, "rpm_limit": rpm,
                "events": [float(last)] * spent,
                "last_seen": float(last),
                "migrated_from": "token-bucket-v1"}
    raise CorruptState("unknown state shape")


def _save(state: dict) -> None:
    tmp = STATE_PATH.with_suffix(".tmp")
    with open(tmp, "w") as fh:
        fh.write(json.dumps(state))
        fh.flush()
        os.fsync(fh.fileno())
    tmp.replace(STATE_PATH)
    dfd = os.open(STATE_PATH.parent, os.O_RDONLY)
    try:
        os.fsync(dfd)
    finally:
        os.close(dfd)


def _effective_now(state: dict, now: float) -> float:
    """Clock-rewind guard: time never moves backward past the last
    persisted observation or the newest admitted event."""
    newest = state["events"][-1] if state["events"] else 0.0
    return max(now, state.get("last_seen", 0.0), newest)


def _prune(state: dict, eff_now: float) -> list[float]:
    """Events inside the rolling window (eff_now-60, ...]. Future
    events (clock rewind) stay: their age is negative, still counted."""
    cutoff = eff_now - WINDOW_S
    return [e for e in state["events"] if e > cutoff]


def _state_view(state: dict, eff_now: float, active: list[float],
                error: str = "") -> dict:
    rpm = state["rpm_limit"]
    free = max(0, rpm - len(active))
    if free >= 1:
        wait_s = 0.0
    elif active:
        wait_s = max(0.0, active[0] + WINDOW_S - eff_now)
    else:
        wait_s = WINDOW_S
    view = {"rpm_limit": rpm,
            "tokens_available": free,
            "window_events": len(active),
            "retry_after_s": round(wait_s, 2),
            "observed_at": eff_now}
    if error:
        view["error"] = error
    return view


def _denied_view(now: float, error: str) -> dict:
    return {"rpm_limit": DEFAULT_RPM, "tokens_available": 0,
            "window_events": None, "retry_after_s": WINDOW_S,
            "observed_at": now, "error": error}


def acquire(n: int = 1, now: float | None = None) -> tuple[bool, dict]:
    """
    Admit n calls iff fewer than rpm_limit events are in the rolling
    60s window. Returns (acquired, state). Call #11 inside any rolling
    minute is impossible. Corrupt state denies. `now` injectable for
    tests; production uses real time.
    """
    now = _now() if now is None else now
    if not (isinstance(n, int) and not isinstance(n, bool) and n >= 1):
        return False, _denied_view(now, f"invalid n: {n!r}")
    fh = _locked()
    try:
        try:
            state = _load()
        except CorruptState as e:
            return False, _denied_view(now, f"corrupt_state: {e}")
        eff = _effective_now(state, now)
        active = _prune(state, eff)
        state["last_seen"] = eff
        if len(active) + n <= state["rpm_limit"]:
            state["events"] = active + [eff] * n
            _save(state)
            return True, _state_view(state, eff, state["events"])
        state["events"] = active
        _save(state)
        return False, _state_view(state, eff, active)
    finally:
        fcntl.flock(fh, fcntl.LOCK_UN)
        fh.close()


def peek(now: float | None = None) -> dict:
    """Read current window state without consuming. Corrupt state
    reports zero availability, never a full bucket."""
    now = _now() if now is None else now
    fh = _locked()
    try:
        try:
            state = _load()
        except CorruptState as e:
            return _denied_view(now, f"corrupt_state: {e}")
        eff = _effective_now(state, now)
        return _state_view(state, eff, _prune(state, eff))
    finally:
        fcntl.flock(fh, fcntl.LOCK_UN)
        fh.close()


def set_rpm_limit(rpm: int, reason: str = "",
                  now: float | None = None) -> dict:
    """Obey a lower discovered limit. Records why. Same lock as
    acquire; corrupt state raises instead of being overwritten."""
    if not (isinstance(rpm, int) and not isinstance(rpm, bool)
            and 1 <= rpm <= DEFAULT_RPM):
        raise ValueError(f"invalid rpm: {rpm!r}")
    fh = _locked()
    try:
        state = _load()  # CorruptState propagates: fail closed.
        eff = _effective_now(state, _now() if now is None else now)
        state["rpm_limit"] = rpm
        state["events"] = _prune(state, eff)
        state["last_seen"] = eff
        state["limit_reason"] = reason
        state["limit_set_at"] = eff
        _save(state)
        return _state_view(state, eff, state["events"])
    finally:
        fcntl.flock(fh, fcntl.LOCK_UN)
        fh.close()


def reset_for_tests() -> None:
    fh = _locked()
    try:
        if STATE_PATH.exists():
            STATE_PATH.unlink()
    finally:
        fcntl.flock(fh, fcntl.LOCK_UN)
        fh.close()
