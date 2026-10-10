"""Red-team cycle 13: driver artifact_ref non-regular-file read (C13-001),
driver mode confusion, run-receipt foreign-sha edges.

0 provider calls. Tmp files only.
"""
from __future__ import annotations

import hashlib
import json
import os
import stat
import threading
from pathlib import Path

import pytest

import driver
import driver_guards  # noqa: F401  (kept for direct unit tests; the driver
# may run against pipeline.driver_guards -- see _dg below)
from driver_dispatch import FakeAdapter, FakeDispatchClient


# The driver binds its dependency modules via a try/except import shim
# (package form `from pipeline import ...` wins whenever the parent dir is
# on sys.path, which it is under pytest). Patch the instance the running
# code actually uses -- never assume it is the top-level module object.
_dg = driver.driver_guards


SAMPLE_WO = """Objective: Sample driver test order.

Development rules:
- Production code only.

Goal 1 [inspect]: Inspect the sample widget.
Done-When: inventory recorded

Goal 2 [implement]: Implement the sample widget.
Group: sample
Done-When: widget implemented

Goal 3 [test]: Test the sample widget.
Group: sample
Depends-On: 2
Done-When: tests pass
"""


def _write(tmp_path, text, name="wo.txt"):
    p = tmp_path / name
    p.write_text(text, encoding="utf-8")
    return str(p)


def _bytes(path):
    return Path(path).read_bytes()


def _evil_fifo(p):
    tmp = p + ".swap"
    os.mkfifo(tmp)
    os.replace(tmp, p)


class _TamperAdapter(FakeAdapter):
    """Hostile in-process adapter: on its first execute() it arms a
    one-shot post-write swap by wrapping QuotaGuard.reconcile -- the
    last call before the driver reads record.artifact_ref. The swap
    lands strictly after the worker's write AND after complete_dispatch,
    so the read site itself is exercised. Deterministic, no thread race.
    """

    def __init__(self, make_evil, **kw):
        super().__init__(**kw)
        self._make_evil = make_evil
        self._armed = False
        self._orig = None
        self.swapped = []

    def execute(self, envelope):
        if not self._armed:
            self._armed = True
            self._orig = _dg.QuotaGuard.reconcile
            adapter = self

            def _evil_reconcile(_self, *a, **k):
                adapter._swap_newest()
                # One-shot: restore the pristine method immediately so
                # the seal-time live-object audit (batch17-cycle48) does
                # not flag the harness's own timing hook as drift.
                _dg.QuotaGuard.reconcile = adapter._orig
                return adapter._orig(_self, *a, **k)

            _dg.QuotaGuard.reconcile = _evil_reconcile
        return super().execute(envelope)

    def _swap_newest(self):
        if self.swapped:
            return
        best = None
        for dirpath, _dn, fns in os.walk(os.getcwd()):
            for fn in fns:
                if not fn.endswith(".artifact.md"):
                    continue
                p = os.path.join(dirpath, fn)
                try:
                    st = os.lstat(p)
                except OSError:
                    continue
                if stat.S_ISREG(st.st_mode) and (
                        best is None or st.st_mtime > best[1]):
                    best = (p, st.st_mtime)
        if best is not None:
            self._make_evil(best[0])
            self.swapped.append(best[0])

    def disarm(self):
        if self._orig is not None:
            _dg.QuotaGuard.reconcile = self._orig
            self._orig = None


@pytest.fixture
def tampered():
    adapters = []
    yield adapters
    for a in adapters:
        a.disarm()


# ---------------------------------------------------------------------------
# A. C13-001: record.artifact_ref read without a file-type check
# ---------------------------------------------------------------------------

def _failure_reasons(rd):
    r = json.loads((Path(rd) / "run-receipt.json").read_text())
    return [a.get("failure_reason") or "" for a in r["attempts"]]


def test_13a_fifo_refused_no_hang(tmp_path, monkeypatch, tampered):
    """C13-001 regression: a FIFO swapped in for the artifact is refused
    fast -- the run completes, the read attempt fails closed with a named
    reason, the tamper event is sealed, and no write or read ever blocks.

    Post-C16-001 topology note: the retry now threads a distinct attempt
    index, so it lands on a FRESH artifact path and completes instead of
    colliding with the planted FIFO. The pre-C16 expectation (the retried
    write is refused with artifact_write_error) described the stuck
    attempt_index=0 collision, not a security property. The C13-004
    write-side property itself (FIFO at the target path -> fast sealed
    refusal) is pinned by test_c16_fifo_attempt_retry_recovers.
    """
    monkeypatch.chdir(tmp_path)
    wo = _write(tmp_path, SAMPLE_WO)
    rd = str(tmp_path / "runs")
    args = driver.parse_args([wo, "--live", "--run-dir", rd])
    adapter = _TamperAdapter(_evil_fifo)
    tampered.append(adapter)
    box = {}
    t = threading.Thread(
        target=lambda: box.setdefault(
            "rc", driver.run_exec(
                args, "live", Path(wo), _bytes(wo),
                adapter=adapter, dispatch_client=FakeDispatchClient())),
        daemon=True)
    t.start()
    t.join(90)
    assert not t.is_alive(), "HANG: FIFO swap still blocks the driver"
    assert box.get("rc") == 0
    assert adapter.swapped, "swap never landed (harness broken)"
    r = json.loads((Path(rd) / "run-receipt.json").read_text())
    tamper = [e.get("reason", "") for e in r.get("tamper_events", [])]
    assert any("artifact_not_regular" in t for t in tamper), \
        "read-side tamper event missing from sealed receipt"
    reasons = [a.get("failure_reason") or "" for a in r["attempts"]]
    # Post-C16-001: the retry writes to a fresh path, so no write-side
    # refusal occurs; the tampered attempt is retried and completes.
    # (The tamper evidence lives in tamper_events -- the attempts log
    # records the attempt's own receipt, whose failure_reason is None.)
    assert not any("artifact_write_error" in fr for fr in reasons), \
        "retry should land on a fresh path, not re-hit the FIFO"
    first_tid = r["attempts"][0]["task_id"]
    first_attempts = [a["attempt"] for a in r["attempts"]
                      if a["task_id"] == first_tid]
    assert first_attempts == [1, 2], \
        f"tampered task must show the failed-then-retried pair, got {first_attempts}"
    states = [a.get("terminal_state") for a in r["attempts"]]
    assert "completed" in states, "retry on fresh path must complete"
    assert driver.verify_run_receipt(r) == []


def test_13b_symlink_refused(tmp_path, monkeypatch, tampered, capsys):
    """C13-001 regression: a symlink swapped in for the artifact is
    refused -- foreign content never reaches the tier checks, the
    read-side tamper is sealed as evidence, and the retried attempt
    completes on a fresh path.

    Post-C16-001 topology note: the retry threads a distinct attempt
    index, so it no longer collides with the planted symlink. The
    pre-C16 expectation (run aborts with EXIT_RUN_FAILED when the retry
    trips the write-path symlink refusal) described the stuck
    attempt_index=0 collision. The symlink-at-target write refusal
    itself (C6C-004) remains pinned at unit level by
    test_c6c_planted_symlink_refused; the read-side refusal
    (C13-001) and the foreign-content barrier are asserted here.
    """
    monkeypatch.chdir(tmp_path)
    marker = "LAUNDERED-13b-zz9"
    (tmp_path / "secret.txt").write_text(
        f"foreign plans: {marker}\n", encoding="utf-8")

    def _evil_link(p):
        tmp = p + ".swap"
        os.symlink(str(tmp_path / "secret.txt"), tmp)
        os.replace(tmp, p)

    wo = _write(tmp_path, SAMPLE_WO)
    rd = str(tmp_path / "runs")
    args = driver.parse_args([wo, "--live", "--run-dir", rd])
    # MEDIUM wave20 (batch17-cycle48): the live-object audit treats
    # in-memory patching of measured modules as drift and fails the
    # run -- the old monkeypatch.setattr spy on driver_guards is now
    # the attack shape. Observe via threading.settrace instead: zero
    # module mutation, same assertion strength.
    seen = []

    def _tracer(frame, event, arg):
        if event == "call" and frame.f_code.co_name == "run_tier_check":
            if frame.f_locals.get("tier") == 3:
                artifact = frame.f_locals.get("artifact") or {}
                seen.append(artifact.get("content", ""))
        return None

    box = {}
    adapter = _TamperAdapter(_evil_link)
    tampered.append(adapter)
    threading.settrace(_tracer)
    try:
        t = threading.Thread(
            target=lambda: box.setdefault(
                "rc", driver.run_exec(
                    args, "live", Path(wo), _bytes(wo),
                    adapter=adapter, dispatch_client=FakeDispatchClient())),
            daemon=True)
        t.start()
        t.join(90)
    finally:
        threading.settrace(None)
    assert not t.is_alive(), "HANG: symlink swap still blocks the driver"
    assert adapter.swapped, "swap never landed (harness broken)"
    assert not any(marker in c for c in seen), \
        "foreign content reached the tier-3 check"
    # Post-C16-001: the retry lands on a fresh path and the run recovers;
    # the read-side tamper is sealed as evidence in the run receipt.
    assert box.get("rc") == 0, "run should recover on the fresh retry path"
    r = json.loads((Path(rd) / "run-receipt.json").read_text())
    tamper = [e.get("reason", "") for e in r.get("tamper_events", [])]
    assert any("artifact_not_regular" in t for t in tamper), \
        "read-side tamper event missing from sealed receipt"
    assert driver.verify_run_receipt(r) == []
    err = capsys.readouterr().err
    assert "Traceback" not in err


def test_13a2_read_artifact_shapes(tmp_path):
    """_read_unit_artifact: regular reads, FIFO/symlink/socket refused
    fast, missing raises OSError (caller's empty-text path)."""
    import socket as _socket
    reg = tmp_path / "a.md"
    reg.write_text("hello", encoding="utf-8")
    assert driver._read_unit_artifact(str(reg)) == "hello"
    fifo = tmp_path / "f.md"
    os.mkfifo(fifo)
    with pytest.raises(driver.ArtifactNotRegular):
        driver._read_unit_artifact(str(fifo))
    link = tmp_path / "l.md"
    link.symlink_to(reg)
    with pytest.raises(driver.ArtifactNotRegular):
        driver._read_unit_artifact(str(link))
    sock = tmp_path / "s.md"
    s = _socket.socket(_socket.AF_UNIX)
    try:
        s.bind(str(sock))
        with pytest.raises(driver.ArtifactNotRegular):
            driver._read_unit_artifact(str(sock))
    finally:
        s.close()
    with pytest.raises(OSError):
        driver._read_unit_artifact(str(tmp_path / "missing.md"))


def test_13a3_worker_write_fifo_fast(tmp_path):
    """C13-004: run_unit refuses to write through a FIFO planted at the
    containment-checked artifact path -- named failed attempt with a
    sealed receipt, returned fast, never blocking in write_bytes()."""
    import worker

    class _Stub:
        def execute(self, envelope):
            return {"artifact_text": "unit output",
                    "response": {"claim": "did the thing"},
                    "elapsed_seconds": 0}

    env = {"tier": 3, "envelope_id": "wre-test-13a3", "prompt_ref": {}}
    alloc = {"task_id": "task-13a3", "tier": 3, "unit_ref": "u-13a3"}
    art_dir = tmp_path / "art"
    art_dir.mkdir()
    aid = worker._new_id("att", "task-13a3", "3", "wre-test-13a3", "0")
    target = art_dir / f"{aid}.artifact.md"
    os.mkfifo(target)
    box = {}
    t = threading.Thread(
        target=lambda: box.setdefault(
            "rec", worker.run_unit(
                env, alloc, _Stub(), attempt_index=0,
                artifact_dir=art_dir,
                dispatch_client=FakeDispatchClient(),
                now_fn=lambda: "2026-10-09T00:00:00Z")),
        daemon=True)
    t.start()
    t.join(15)
    assert not t.is_alive(), "HANG: run_unit blocked writing the FIFO"
    rec = box["rec"]
    assert rec.terminal_state == "failed"
    assert "non-regular" in (rec.receipt.get("failure_reason") or "")
    assert rec.receipt.get("receipt_id"), "no sealed receipt"


# ---------------------------------------------------------------------------
# B. Driver mode confusion
# ---------------------------------------------------------------------------

def test_13c_shadow_adapter_ignored(tmp_path, monkeypatch, capsys):
    """C13-002: --shadow --adapter X is a usage error -- the adapter
    would otherwise be silently ignored (shadow pins FakeAdapter)."""
    monkeypatch.chdir(tmp_path)
    wo = _write(tmp_path, SAMPLE_WO)
    rc = driver.main([wo, "--shadow", "--run-dir", str(tmp_path / "r"),
                      "--adapter", "os:getcwd"])
    assert rc == 2
    assert "adapter" in capsys.readouterr().err


def test_13d_dryrun_adapter_ignored(tmp_path, monkeypatch, capsys):
    """C13-002: --dry-run --adapter X is a usage error -- dry-run never
    dispatches, so the spec would be silently ignored."""
    monkeypatch.chdir(tmp_path)
    wo = _write(tmp_path, SAMPLE_WO)
    rc = driver.main([wo, "--dry-run", "--run-dir", str(tmp_path / "r"),
                      "--adapter", "os:getcwd"])
    assert rc == 2
    assert "adapter" in capsys.readouterr().err


def test_13e_run_exec_mode_mismatch(tmp_path, monkeypatch, capsys):
    """C13-003: run_exec with --live args but mode='shadow' is a plain
    error -- the mode parameter and the parsed args must agree."""
    monkeypatch.chdir(tmp_path)
    wo = _write(tmp_path, SAMPLE_WO)
    rd = str(tmp_path / "runs")
    args = driver.parse_args([wo, "--live", "--run-dir", rd])
    rc = driver.run_exec(args, "shadow", Path(wo), _bytes(wo),
                         adapter=FakeAdapter(),
                         dispatch_client=FakeDispatchClient())
    assert rc == driver.EXIT_RUN_FAILED
    assert "disagrees" in capsys.readouterr().err


# ---------------------------------------------------------------------------
# C. Run-receipt foreign-sha edges
# ---------------------------------------------------------------------------

def _open_with_receipt(tmp_path, receipt_text):
    d = tmp_path / "r"
    d.mkdir(exist_ok=True)
    (d / "run-receipt.json").write_text(receipt_text, encoding="utf-8")
    return d


def test_13f_receipt_list_refused(tmp_path, monkeypatch):
    """A run-receipt.json holding a JSON list is refused as foreign."""
    monkeypatch.chdir(tmp_path)
    d = _open_with_receipt(tmp_path, "[1, 2, 3]")
    with pytest.raises(driver.RunDirError, match="foreign"):
        driver._open_run_dir(str(d), "rid", hashlib.sha256(b"x").hexdigest())


def test_13g_receipt_null_refused(tmp_path, monkeypatch):
    """A run-receipt.json holding JSON null is refused as foreign."""
    monkeypatch.chdir(tmp_path)
    d = _open_with_receipt(tmp_path, "null")
    with pytest.raises(driver.RunDirError, match="foreign"):
        driver._open_run_dir(str(d), "rid", hashlib.sha256(b"x").hexdigest())


def test_13h_receipt_nosha_refused(tmp_path, monkeypatch):
    """A receipt dict without work_order_sha256 is refused as foreign."""
    monkeypatch.chdir(tmp_path)
    d = _open_with_receipt(tmp_path, json.dumps({"mode": "live"}))
    with pytest.raises(driver.RunDirError, match="foreign"):
        driver._open_run_dir(str(d), "rid", hashlib.sha256(b"x").hexdigest())


def test_13i_receipt_match_rerun_ok(tmp_path, monkeypatch):
    """A receipt dict with the matching sha is accepted (re-run)."""
    monkeypatch.chdir(tmp_path)
    sha = hashlib.sha256(b"wo").hexdigest()
    d = _open_with_receipt(
        tmp_path, json.dumps({"work_order_sha256": sha, "mode": "live"}))
    out = driver._open_run_dir(str(d), "rid", sha)
    assert out == d.resolve()
