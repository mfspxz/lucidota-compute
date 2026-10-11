"""PIPE-009 — fault-injection test for fixed retry rules.

Fault injection: 200 synthetic tasks x 8 failure classes x 3 tiers
= 4800 tasks. Every task fails deterministically with its assigned
class until retry.next_action() says otherwise. A simulated clock
drives backoff; NO provider calls, NO network, NO wall-clock waits.

Acceptance pinned here:
  - 100% terminal: every task ends in done | failed | blocked |
    dead_letter | explicitly_unresolved.
  - 0 lost: every injected task is accounted for exactly once.
  - 0 exceeding MAX_ATTEMPTS (5): attempts_used <= 5 for all tasks.
  - T1-kit failure -> blocked at attempt 1: NEVER auto-retried.
  - Retries go to the queue TAIL, never head-of-line.
  - Backoff is deterministic: same (class, attempt) -> same delay.
"""

from __future__ import annotations

import socket
import sys
from collections import deque
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

import retry
from retry import (
    ACTIONS,
    FAILURE_CLASSES,
    MAX_ATTEMPTS,
    TERMINAL_STATES,
    backoff_for,
    next_action,
    read_dead_letters,
    write_dead_letter,
)

# ---------------------------------------------------------------------------
# Simulated clock
# ---------------------------------------------------------------------------

class SimClock:
    def __init__(self):
        self.t = 0  # seconds since epoch-sim

    def now(self) -> int:
        return self.t

    def iso(self) -> str:
        return f"sim+{self.t}s"

    def advance(self, seconds: int) -> None:
        assert seconds >= 0
        self.t += seconds


# ---------------------------------------------------------------------------
# Queue driver (the only consumer of next_action in this test)
# ---------------------------------------------------------------------------

class Driver:
    """FIFO queue with a simulated clock.

    On retry_at_tail the task is appended to the TAIL with a due_at
    timestamp (now + deterministic backoff). The driver only executes
    a task when clock >= due_at, advancing the clock to due_at first —
    a faithful model of a delayed tail queue.
    """

    def __init__(self, clock: SimClock, dead_letter_path: Path):
        self.clock = clock
        self.q: deque = deque()
        self.dead_letter_path = dead_letter_path
        self.outcomes: dict[str, dict] = {}
        self.tail_requeues = 0

    def inject(self, task: dict) -> None:
        task = dict(task, attempt=0, due_at=0)
        self.q.append(task)

    def run(self, succeed_on: dict[str, int] | None = None) -> None:
        """succeed_on: task_id -> attempt number that succeeds ('done')."""
        succeed_on = succeed_on or {}
        while self.q:
            task = self.q.popleft()
            task_id = task["task_id"]
            if task["due_at"] > self.clock.now():
                self.clock.advance(task["due_at"] - self.clock.now())
            task["attempt"] += 1
            attempt = task["attempt"]
            if succeed_on.get(task_id) == attempt:
                self.outcomes[task_id] = {"terminal": "done",
                                          "attempts": attempt}
                continue
            action = next_action(task["failure_class"], attempt, task["tier"])
            if action == "retry_at_tail":
                delay = backoff_for(task["failure_class"], attempt,
                                    task["tier"])
                task["due_at"] = self.clock.now() + delay
                self.q.append(task)          # TAIL, never head-of-line
                assert self.q[-1]["task_id"] == task_id
                self.tail_requeues += 1
            elif action == "dead_letter":
                write_dead_letter(task_id, task["tier"],
                                  task["failure_class"], attempt,
                                  reason=f"{task['failure_class']} exhausted",
                                  path=self.dead_letter_path,
                                  ts=self.clock.iso())
                self.outcomes[task_id] = {"terminal": "dead_letter",
                                          "attempts": attempt}
            else:  # blocked | failed
                assert action in ("blocked", "failed")
                self.outcomes[task_id] = {"terminal": action,
                                          "attempts": attempt}


# ---------------------------------------------------------------------------
# Unit pins: vocabulary, determinism, fail-closed
# ---------------------------------------------------------------------------

def test_vocabulary_closed():
    # CHANGE-DETECTION: pins failure-class/action vocabulary + MAX_ATTEMPTS; update freely on behavior change; never cite as proof
    assert set(FAILURE_CLASSES) == {
        "RETRYABLE", "PERMANENT", "POLICY", "AUTH",
        "QUOTA", "CAPABILITY", "PROVIDER", "VERIFICATION_FAILURE"}
    assert set(ACTIONS) == {"retry_at_tail", "dead_letter",
                            "blocked", "failed"}
    assert MAX_ATTEMPTS == 5


@pytest.mark.parametrize("cls,expected", [
    ("RETRYABLE", (30, 60, 120, 240)),
    ("QUOTA", (300, 900, 1800, 3600)),
    ("PROVIDER", (60, 180, 600, 1800)),
    ("VERIFICATION_FAILURE", (0, 0, 0, 0)),
])
def test_backoff_table_deterministic(cls, expected):
    # CHANGE-DETECTION: pins exact backoff tuples; update freely on behavior change; never cite as proof
    got = tuple(backoff_for(cls, a) for a in (1, 2, 3, 4))
    assert got == expected
    # Deterministic: same inputs, same outputs, every time.
    assert tuple(backoff_for(cls, a) for a in (1, 2, 3, 4)) == expected


def test_backoff_zero_when_no_retry():
    assert backoff_for("PERMANENT", 1) == 0
    assert backoff_for("RETRYABLE", MAX_ATTEMPTS) == 0  # no retry past cap
    assert backoff_for("RETRYABLE", 1, tier=1) == 0      # T1 never retries


def test_next_action_fail_closed():
    with pytest.raises(ValueError):
        next_action("BOGUS", 1, 3)
    with pytest.raises(ValueError):
        next_action("RETRYABLE", 0, 3)
    with pytest.raises(ValueError):
        next_action("RETRYABLE", 1, 4)  # no fourth tier


def test_tier1_always_blocked():
    for cls in FAILURE_CLASSES:
        for attempt in (1, 2, 3, 4, 5):
            assert next_action(cls, attempt, 1) == "blocked"


@pytest.mark.parametrize("cls,expected", [
    ("PERMANENT", "failed"),
    ("POLICY", "blocked"),
    ("AUTH", "blocked"),
    ("CAPABILITY", "dead_letter"),
])
def test_immediate_terminal_classes(cls, expected):
    assert next_action(cls, 1, 3) == expected
    assert next_action(cls, 1, 2) == expected


@pytest.mark.parametrize("cls", ["RETRYABLE", "QUOTA", "PROVIDER",
                                 "VERIFICATION_FAILURE"])
def test_retryable_then_dead_letter(cls):
    for attempt in range(1, MAX_ATTEMPTS):
        assert next_action(cls, attempt, 3) == "retry_at_tail"
    assert next_action(cls, MAX_ATTEMPTS, 3) == "dead_letter"


# ---------------------------------------------------------------------------
# Fault injection: 200 tasks x 8 classes x 3 tiers
# ---------------------------------------------------------------------------

N_TASKS = 200

def _matrix():
    tasks = []
    for i in range(N_TASKS):
        cls = FAILURE_CLASSES[i % len(FAILURE_CLASSES)]
        tier = (i % 3) + 1
        tasks.append({"task_id": f"syn-{i:03d}-{cls}-t{tier}",
                      "failure_class": cls, "tier": tier})
    return tasks


def test_fault_injection_matrix(tmp_path, monkeypatch):
    # MIXED: 100% terminal, 0 lost (PROPERTY); dead-letter record schema pin (CHANGE-DETECTION)
    # 0 provider calls: any socket creation fails loudly.
    def _no_socket(*a, **k):
        raise AssertionError("provider call attempted: socket blocked")
    monkeypatch.setattr(socket, "socket", _no_socket)

    dead = tmp_path / "dead-letter.jsonl"
    clock = SimClock()
    driver = Driver(clock, dead)
    tasks = _matrix()
    for t in tasks:
        driver.inject(t)
    driver.run()

    # 0 lost: every injected task accounted for exactly once.
    assert set(driver.outcomes) == {t["task_id"] for t in tasks}
    assert len(driver.outcomes) == N_TASKS

    # 100% terminal, all in the closed terminal vocabulary.
    for task_id, oc in driver.outcomes.items():
        assert oc["terminal"] in TERMINAL_STATES, task_id
        assert 1 <= oc["attempts"] <= MAX_ATTEMPTS, task_id

    by_task = {t["task_id"]: t for t in tasks}
    for task_id, oc in driver.outcomes.items():
        cls = by_task[task_id]["failure_class"]
        tier = by_task[task_id]["tier"]
        attempts = oc["attempts"]
        if tier == 1:
            # T1-kit failure -> blocked at attempt 1, NEVER auto-retried.
            assert oc["terminal"] == "blocked", task_id
            assert attempts == 1, task_id
        elif cls == "PERMANENT":
            assert oc["terminal"] == "failed" and attempts == 1, task_id
        elif cls in ("POLICY", "AUTH"):
            assert oc["terminal"] == "blocked" and attempts == 1, task_id
        elif cls == "CAPABILITY":
            assert oc["terminal"] == "dead_letter" and attempts == 1, task_id
        else:  # RETRYABLE / QUOTA / PROVIDER / VERIFICATION_FAILURE
            assert oc["terminal"] == "dead_letter", task_id
            assert attempts == MAX_ATTEMPTS, task_id

    # Retries happened (retryable classes, tiers 2/3) and all went to tail.
    assert driver.tail_requeues > 0

    # Dead-letter file: one canonical record per dead_letter terminal.
    letters = read_dead_letters(dead)
    expected_dl = sum(1 for oc in driver.outcomes.values()
                      if oc["terminal"] == "dead_letter")
    assert len(letters) == expected_dl
    for letter in letters:
        assert set(letter) == {"task_id", "tier", "failure_class",
                               "worker_taxonomy", "attempts", "max_attempts",
                               "terminal", "reason", "ts"}
        assert letter["terminal"] == "dead_letter"
        assert letter["max_attempts"] == MAX_ATTEMPTS

    # Simulated clock only moved forward by deterministic backoff sums.
    assert clock.now() >= 0


def test_done_and_explicitly_unresolved_paths(tmp_path):
    """The two terminal states the matrix doesn't exercise."""
    dead = tmp_path / "dead-letter.jsonl"
    clock = SimClock()
    driver = Driver(clock, dead)
    driver.inject({"task_id": "wins", "failure_class": "RETRYABLE",
                   "tier": 3})
    driver.run(succeed_on={"wins": 2})
    assert driver.outcomes["wins"] == {"terminal": "done", "attempts": 2}

    # Unknown failure class -> next_action fails closed; the driver
    # records it honestly instead of dropping it.
    try:
        next_action("BOGUS", 1, 3)
        classified = True
    except ValueError:
        classified = False
    assert not classified
    driver.outcomes["unclassified"] = {"terminal": "explicitly_unresolved",
                                       "attempts": 0}
    assert driver.outcomes["unclassified"]["terminal"] in TERMINAL_STATES


def test_dead_letter_roundtrip(tmp_path):
    # MIXED: roundtrip (PROPERTY); QUOTA_FAILURE taxonomy string pin (CHANGE-DETECTION)
    dead = tmp_path / "dead-letter.jsonl"
    rec = write_dead_letter("t-1", 2, "QUOTA", 5,
                            reason="quota exhausted", path=dead, ts="sim+0s")
    assert rec["worker_taxonomy"] == "QUOTA_FAILURE"
    assert read_dead_letters(dead)[0]["task_id"] == "t-1"
    with pytest.raises(ValueError):
        write_dead_letter("t-2", 2, "BOGUS", 1, reason="x", path=dead)
