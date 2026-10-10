"""RED-TEAM cycle 6 lane 6C — hostile artifact content + retry termination.

Attacks vs worker.run_unit's artifact-handling region (worker.py) and the
retry policy core (retry.py). Fake adapters / virtual time only,
0 provider calls.

Defects fixed this cycle:
  C6C-001 [HIGH]   lone-surrogate artifact_text -> raw UnicodeEncodeError
                   escaped run_unit: no sealed receipt, no fail_dispatch.
                   Now: named failed attempt (adapter_malformed, UTF-8).
  C6C-002 [MEDIUM] artifact write OSError (mkdir/write_bytes: unwritable
                   dir, file-where-dir-expected, ENOSPC) escaped raw.
                   Now: named failed attempt (artifact_write_error).
  C6C-003 [MEDIUM] artifact_dir with ".." wrote outside the named dir;
                   a symlink-to-outside artifact_dir was followed blindly.
                   Now: base fully resolved first; writes stay inside the
                   resolved base, never somewhere the caller did not name.
  C6C-004 [HIGH]   predictable artifact filename ("att-"+12 hex) with no
                   symlink check: a pre-planted symlink at the target was
                   followed, clobbering an outside file (proven "PWNED").
                   Now: symlink at the target path -> WorkerError before
                   any dispatch is created; outside file untouched.

Behavior locks (verified deterministic, must keep holding):
  hostile artifact_text types (int/None/dict/list/bytes/"") -> failed
    adapter_malformed, no file, fail_dispatch recorded
  exactly MAX_ARTIFACT_CHARS -> completed; MAX+1 -> failed, no file
  traversal strings / null bytes / receipt-shaped JSON in CONTENT are
    stored as opaque bytes; the filename stem is always hex
  artifact is never parsed as a receipt: receipt.artifact_sha256 ==
    sha256(raw bytes); forged receipt_id inside content is inert
  next_action terminates for every class/tier: retry_at_tail only while
    attempt < MAX_ATTEMPTS; at/after MAX_ATTEMPTS the exhausted action
    holds forever (no infinite loop, virtual time or not)
  alternating RETRYABLE/PERMANENT -> deterministic terminal state
  MAX_ATTEMPTS=0/1 -> first retryable failure goes terminal immediately
  1000-task retry storm -> all dead_letter at exactly 5 attempts,
    deterministic across runs, bounded dead-letter file
  AttemptRecord constructor fuzz: only the 6 closed states accepted;
    case/whitespace/unicode lookalikes rejected; a str subclass carrying
    exactly "completed" is accepted and compares == "completed"
    downstream (consistent, no misroute)
"""

from __future__ import annotations

import hashlib
import json
import os
import sys
import types
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

import retry
import worker
from retry import MAX_ATTEMPTS, backoff_for, next_action
from retry import read_dead_letters, write_dead_letter
from worker import AttemptRecord, WorkerError, run_unit


# ---------------------------------------------------------------------------
# fakes
# ---------------------------------------------------------------------------

class FakeDispatch:
    """In-memory dispatch stand-in. No disk, no network."""

    def __init__(self):
        self.created = []
        self.failed = []

    def create_dispatch(self, decision, task_id="", expected_artifact="",
                        deadline_seconds=0, source="", run_id=""):
        self.created.append(expected_artifact)
        return types.SimpleNamespace(dispatch_id="dsp-fake")

    def mark_executing(self, dispatch_id):
        pass

    def complete_dispatch(self, dispatch_id, artifact_path,
                          verification=None):
        assert Path(artifact_path).is_file(), "artifact must exist"
        return {"status": "completed", "artifact_path": artifact_path}

    def fail_dispatch(self, dispatch_id, reason):
        self.failed.append(reason)


def _adapter(text, elapsed=1):
    class _A:
        def execute(self, envelope):
            return {"artifact_text": text, "response": None,
                    "elapsed_seconds": elapsed}
    return _A()


def _env():
    return {"schema": worker.ASSIGNMENT_SCHEMA, "tier": 3,
            "envelope_id": "e1",
            "prompt_ref": {"prompt_id": "p", "version": "1",
                           "sha256": "s"}}


def _alloc():
    return {"task_id": "t1", "tier": 3}


_NOW = lambda: "2026-10-09T00:00:00+00:00"  # noqa: E731


def _run(text, artifact_dir, disp=None, **kw):
    disp = disp if disp is not None else FakeDispatch()
    ad = None if artifact_dir is None else str(artifact_dir)
    rec = run_unit(_env(), _alloc(), _adapter(text, **kw),
                   artifact_dir=ad, dispatch_client=disp,
                   now_fn=_NOW)
    return rec, disp


# ---------------------------------------------------------------------------
# Attack 1: hostile artifact_text
# ---------------------------------------------------------------------------

def test_c6c_traversal_strings_inert(tmp_path):
    # Content is opaque bytes; the filename is hex. Nothing escapes.
    evil = "../../etc/passwd\n..\\..\\win.ini\n\x00root:x:0:0"
    rec, _ = _run(evil, tmp_path)
    assert rec.terminal_state == "completed"
    files = list(tmp_path.rglob("*.artifact.md"))
    assert len(files) == 1
    assert files[0].read_bytes() == evil.encode("utf-8")
    assert not (tmp_path / "etc").exists()
    assert files[0].name.startswith("att-")


def test_c6c_ten_mb_rejected(tmp_path):
    rec, disp = _run("x" * 10_000_000, tmp_path)
    assert rec.terminal_state == "failed"
    assert "artifact too large" in disp.failed[-1]
    assert list(tmp_path.rglob("*.artifact.md")) == []


def test_c6c_exactly_at_cap_accepted(tmp_path):
    rec, _ = _run("y" * worker.MAX_ARTIFACT_CHARS, tmp_path)
    assert rec.terminal_state == "completed"


def test_c6c_cap_plus_one_rejected(tmp_path):
    rec, disp = _run("y" * (worker.MAX_ARTIFACT_CHARS + 1), tmp_path)
    assert rec.terminal_state == "failed"
    assert "artifact too large" in disp.failed[-1]
    assert list(tmp_path.rglob("*.artifact.md")) == []


def test_c6c_null_bytes_roundtrip(tmp_path):
    blob = "a\x00b\x00\x00c"
    rec, _ = _run(blob, tmp_path)
    assert rec.terminal_state == "completed"
    (f,) = list(tmp_path.rglob("*.artifact.md"))
    assert f.read_bytes() == blob.encode("utf-8")


def test_c6c_receipt_shaped_json_not_receipt(tmp_path):
    # Confused deputy: artifact content that IS valid JSON shaped like a
    # receipt must be treated as opaque bytes, never as a receipt.
    forged = json.dumps({"schema": worker.RECEIPT_SCHEMA,
                         "receipt_id": "wrc-FORGED",
                         "terminal_state": "completed"})
    rec, _ = _run(forged, tmp_path)
    assert rec.terminal_state == "completed"
    r = rec.receipt
    assert r["receipt_id"] != "wrc-FORGED"
    raw = Path(r["artifact_ref"]).read_bytes()
    assert raw == forged.encode("utf-8")
    assert r["artifact_sha256"] == hashlib.sha256(raw).hexdigest()
    assert worker.verify_receipt(r, _env(), raw) == []


@pytest.mark.parametrize("bad", [0, 123, None, {"t": 1}, ["x"],
                                 b"bytes-not-str", "", 3.14, True])
def test_c6c_nonstring_artifact_malformed(tmp_path, bad):
    rec, disp = _run(bad, tmp_path)
    assert rec.terminal_state == "failed"
    assert disp.failed[-1].startswith("adapter_malformed")
    assert rec.receipt["terminal_state"] == "failed"
    assert list(tmp_path.rglob("*.artifact.md")) == []


def test_c6c_lone_surrogate_sealed(tmp_path):
    # C6C-001: used to escape as raw UnicodeEncodeError.
    rec, disp = _run("x\ud800y", tmp_path)
    assert rec.terminal_state == "failed"
    assert "UTF-8" in disp.failed[-1]
    assert rec.receipt["failure_reason"] == disp.failed[-1]
    assert list(tmp_path.rglob("*.artifact.md")) == []


# ---------------------------------------------------------------------------
# Attack 2: artifact write path
# ---------------------------------------------------------------------------

def test_c6c_dotdot_contained(tmp_path):
    # ".." collapses under resolve(): the write stays inside the
    # resolved base -- contained, never outside the named tree.
    rec, _ = _run("hello", tmp_path / ".." / tmp_path.name)
    assert rec.terminal_state == "completed"
    assert list(tmp_path.glob("*.artifact.md")) != []
    assert not (tmp_path.parent / "evil-escape").exists()


def test_c6c_symlink_dir_contained(tmp_path):
    real = tmp_path / "real"
    real.mkdir()
    link = tmp_path / "link"
    link.symlink_to(real, target_is_directory=True)
    rec, _ = _run("via-link", link)
    assert rec.terminal_state == "completed"
    assert list(real.glob("*.artifact.md")) != []
    # nothing written beside/through the link itself
    assert sorted(p.name for p in tmp_path.iterdir()) == ["link", "real"]


def test_c6c_write_oserror_sealed(tmp_path):
    # C6C-002: a file where the dir should be -> OSError at mkdir.
    # Deterministic even as root (chmod probes cannot fail as root).
    blocker = tmp_path / "blocker"
    blocker.write_text("not a dir")
    rec, disp = _run("hello", blocker)
    assert rec.terminal_state == "failed"
    assert disp.failed[-1].startswith("artifact_write_error")
    assert rec.receipt["terminal_state"] == "failed"
    assert rec.receipt["failure_reason"] == disp.failed[-1]


def test_c6c_planted_symlink_refused(tmp_path):
    # C6C-004: deterministic attempt_id lets an fs attacker pre-plant a
    # symlink at the target. Refused before any dispatch is created.
    aid = "att-" + hashlib.sha256(
        "|".join(["t1", "3", "e1", "0"]).encode()).hexdigest()[:12]
    outside = tmp_path / "outside.txt"
    outside.write_text("ORIGINAL")
    (tmp_path / f"{aid}.artifact.md").symlink_to(outside)
    disp = FakeDispatch()
    with pytest.raises(WorkerError, match="symlink"):
        run_unit(_env(), _alloc(), _adapter("PWNED"),
                 artifact_dir=str(tmp_path), dispatch_client=disp,
                 now_fn=_NOW)
    assert disp.created == [] and disp.failed == []
    assert outside.read_text() == "ORIGINAL"


def test_c6c_default_artifact_dir(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    rec, _ = _run("hello", None)
    assert rec.terminal_state == "completed"
    default = Path(worker.__file__).parent / "worker-artifacts"
    assert Path(rec.artifact_ref).parent == default.resolve()
    # cleanup: never leave artifacts in the repo tree
    for f in default.glob("*.artifact.md"):
        f.unlink()
    try:
        default.rmdir()
    except OSError:
        pass


@pytest.mark.skipif(os.geteuid() == 0, reason="chmod is a no-op as root")
def test_c6c_readonly_dir_plain_error(tmp_path):
    ro = tmp_path / "ro"
    ro.mkdir()
    ro.chmod(0o555)
    try:
        rec, disp = _run("hello", ro)
    finally:
        ro.chmod(0o755)
    assert rec.terminal_state == "failed"
    assert disp.failed[-1].startswith("artifact_write_error")


# ---------------------------------------------------------------------------
# Attack 3: retry termination under adversarial faults (virtual time)
# ---------------------------------------------------------------------------

def _drive(fault_fn, tier=3, cap=100000):
    """Simulated fixed retry loop: returns (terminal_action, attempts)."""
    attempt = 0
    while True:
        attempt += 1
        assert attempt <= cap, "retry loop did not terminate"
        action = next_action(fault_fn(attempt), attempt, tier)
        if action == "retry_at_tail":
            continue
        return action, attempt


def test_c6c_always_retryable_terminates():
    action, attempts = _drive(lambda n: "RETRYABLE")
    assert (action, attempts) == ("dead_letter", MAX_ATTEMPTS)


def test_c6c_alternating_fault_deterministic():
    faults = ["RETRYABLE", "PERMANENT"]
    r1 = _drive(lambda n: faults[(n - 1) % 2])
    r2 = _drive(lambda n: faults[(n - 1) % 2])
    assert r1 == r2 == ("failed", 2)


def test_c6c_no_retry_past_max_all_classes():
    # For every class/tier, attempt >= MAX_ATTEMPTS is terminal forever:
    # retry_at_tail can never recur, so no infinite loop exists.
    for cls in retry.FAILURE_CLASSES:
        for tier in (2, 3):
            for attempt in (MAX_ATTEMPTS, MAX_ATTEMPTS + 1,
                            MAX_ATTEMPTS + 99999):
                a = next_action(cls, attempt, tier)
                assert a in ("dead_letter", "failed", "blocked"), (cls, a)
                assert a != "retry_at_tail"


def test_c6c_tier1_always_blocked():
    for cls in retry.FAILURE_CLASSES:
        assert next_action(cls, 1, 1) == "blocked"


def test_c6c_max_attempts_one_boundary(monkeypatch):
    monkeypatch.setattr(retry, "MAX_ATTEMPTS", 1)
    assert next_action("RETRYABLE", 1, 3) == "dead_letter"
    assert backoff_for("RETRYABLE", 1, 3) == 0
    assert _drive(lambda n: "RETRYABLE") == ("dead_letter", 1)


def test_c6c_max_attempts_zero_boundary(monkeypatch):
    monkeypatch.setattr(retry, "MAX_ATTEMPTS", 0)
    assert next_action("RETRYABLE", 1, 3) == "dead_letter"
    assert backoff_for("RETRYABLE", 1, 3) == 0


def test_c6c_backoff_terminal_edges():
    assert backoff_for("RETRYABLE", MAX_ATTEMPTS, 3) == 0
    assert backoff_for("RETRYABLE", 1, 1) == 0
    assert backoff_for("PERMANENT", 1, 3) == 0


# ---------------------------------------------------------------------------
# Attack 4: retry storm -- 1000 tasks, all retryable, simultaneous
# ---------------------------------------------------------------------------

def test_c6c_retry_storm_bounded(tmp_path):
    outcomes = [_drive(lambda n: "RETRYABLE") for _ in range(1000)]
    assert all(o == ("dead_letter", MAX_ATTEMPTS) for o in outcomes)
    # deterministic: a second storm is identical
    again = [_drive(lambda n: "RETRYABLE") for _ in range(1000)]
    assert again == outcomes


def test_c6c_storm_dead_letters_bounded(tmp_path):
    path = tmp_path / "dead-letter.jsonl"
    for i in range(1000):
        write_dead_letter(f"storm-{i:04d}", 3, "RETRYABLE", MAX_ATTEMPTS,
                          "storm test", path=path, ts="2026-10-09T00:00:00Z")
    letters = read_dead_letters(path)
    assert len(letters) == 1000
    assert {L["terminal"] for L in letters} == {"dead_letter"}
    assert {L["attempts"] for L in letters} == {MAX_ATTEMPTS}
    assert len({L["task_id"] for L in letters}) == 1000
    # bounded: ~200 bytes/line, not megabytes
    assert path.stat().st_size < 1_000_000


# ---------------------------------------------------------------------------
# Attack 5: AttemptRecord terminal vocabulary fuzz (C2-001 lock)
# ---------------------------------------------------------------------------

def _rec(state):
    return AttemptRecord(task_id="t", tier=3, attempt=0,
                         allocation_ref="a", artifact_ref="",
                         check_result_ref=None, terminal_state=state)


def test_c6c_closed_vocabulary_accepted():
    for s in ("running", "completed", "failed", "timeout",
              "dead_letter", "blocked"):
        assert _rec(s).terminal_state == s


_FUZZ_REJECT = [
    "Completed", " completed", "completed ", "\tcompleted\n",
    "COMPLETED", "cOMPLETED", "dead-letter", "dead letter",
    "DEAD_LETTER", "done", "Done", "failed ", " failed", "FAILED",
    "", " ", "null", "None", "nil", "running\n", "timeout ",
    "blocked\t", "completed\x00", "сompleted",  # Cyrillic es
    "\uff43ompleted",  # fullwidth c
    "complet\u200bed",  # zero-width space
]


@pytest.mark.parametrize("bad", _FUZZ_REJECT)
def test_c6c_fuzz_rejected(bad):
    with pytest.raises(ValueError, match="closed vocabulary"):
        _rec(bad)


@pytest.mark.parametrize("bad", [None, 0, 123, b"completed",
                                 ["completed"], {"s": "completed"},
                                 ("completed",)])
def test_c6c_nonstr_rejected(bad):
    with pytest.raises(ValueError, match="closed vocabulary"):
        _rec(bad)


def test_c6c_str_subclass_consistent():
    # A str subclass carrying exactly "completed" passes the constructor
    # -- and compares == "completed" downstream too, so it can never be
    # misrouted by driver's `== "completed"` comparisons. Consistent,
    # not a bypass. Anything else is rejected.
    class _S(str):
        pass
    rec = _rec(_S("completed"))
    assert rec.terminal_state == "completed"
    assert rec.terminal_state == "completed"  # downstream comparison
    assert rec.to_dict()["terminal_state"] == "completed"
    with pytest.raises(ValueError, match="closed vocabulary"):
        _rec(_S("Completed"))
