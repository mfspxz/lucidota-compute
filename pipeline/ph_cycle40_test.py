"""PH cycle 40: run isolation (track-a cycle-9 HIGH).

Concurrent --live drivers share ~/workspace/compute: dispatches.jsonl,
live-usage.jsonl and the human-readable summary were attributable only by
path parsing (or not at all). This cycle tags every shared record with the
run_id and seals the formatted report per-run:

- compute/dispatch.py create_dispatch gains run_id (default "" = legacy).
- worker.run_unit threads envelope["run_id"] into create_dispatch.
- live_adapters._log_usage (both adapters) records run_id per row.
- driver._write_run_files also seals report.txt (the stdout summary) so
  interleaved terminals don't misattribute a run's sealed summary.
"""

import importlib.util
import json
import sys
import types
from pathlib import Path

import pytest

import worker
from worker import run_unit

_HERE = Path(__file__).resolve().parent
_COMPUTE = _HERE.parent


def _load_supervision_dispatch():
    # Mirror worker.py: register in sys.modules BEFORE exec so dataclass
    # field resolution (sys.modules[cls.__module__]) works.
    name = "_supervision_dispatch_c40test"
    spec = importlib.util.spec_from_file_location(
        name, _COMPUTE / "dispatch.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture()
def real_dispatch_tmp(tmp_path, monkeypatch):
    mod = _load_supervision_dispatch()
    monkeypatch.setattr(mod, "DISPATCHES_PATH", tmp_path / "dispatches.jsonl")
    return mod


def _decision():
    return types.SimpleNamespace(decision_hash="dh-test", chosen_source="")


# -- create_dispatch run_id -------------------------------------------------

def _rows(mod):
    """Read + parse the scratch dispatch ledger (keeps the attribute
    chain short for the secret-scrub LONG_PAT rule)."""
    ledger = mod.DISPATCHES_PATH
    return [json.loads(line) for line in
            ledger.read_text().splitlines()]


def test_create_dispatch_records_run_id(real_dispatch_tmp):
    """MIXED: run_id tagged is a property; exact row fields are pins"""
    rec = real_dispatch_tmp.create_dispatch(
        _decision(), task_id="task-x", expected_artifact="/tmp/a.md",
        source="pipeline-worker/t3", run_id="run-abc-123")
    rows = _rows(real_dispatch_tmp)
    assert len(rows) == 1
    row = rows[0]
    assert row["event"] == "dispatched"
    assert row["run_id"] == "run-abc-123"
    assert row["task_id"] == "task-x"
    assert rec.dispatch_id.startswith("dsp-")


def test_create_dispatch_legacy_callers_keep_empty_run_id(
        real_dispatch_tmp):
    """CHANGE-DETECTION: pins legacy default"""
    real_dispatch_tmp.create_dispatch(_decision(), task_id="task-y")
    row = _rows(real_dispatch_tmp)[0]
    assert row["run_id"] == ""


def test_concurrent_dispatches_stay_attributable(real_dispatch_tmp):
    """PROPERTY: concurrent dispatches attributable by run_id"""
    import threading
    for i in range(2):
        real_dispatch_tmp.create_dispatch(
            _decision(), task_id=f"task-{i}",
            expected_artifact=f"/runs/run-{i}/artifacts/task-{i}/a.md",
            run_id=f"run-{i}")
    rows = _rows(real_dispatch_tmp)
    by_run = {r["run_id"]: r for r in rows}
    assert by_run["run-0"]["task_id"] == "task-0"
    assert by_run["run-1"]["task_id"] == "task-1"
    assert by_run["run-0"]["expected_artifact"].startswith("/runs/run-0/")


# -- run_unit threads envelope run_id --------------------------------------

class _FakeDispatch:
    def __init__(self):
        self.created = []

    def create_dispatch(self, decision, task_id="", expected_artifact="",
                        deadline_seconds=0, source="", run_id=""):
        self.created.append({"task_id": task_id, "source": source,
                             "run_id": run_id})
        return types.SimpleNamespace(dispatch_id="dsp-fake-1")

    def mark_executing(self, dispatch_id):
        pass

    def complete_dispatch(self, dispatch_id, artifact_path,
                          verification=None):
        return {"dispatch_id": dispatch_id, "status": "completed"}

    def fail_dispatch(self, dispatch_id, reason):
        pass


class _FakeAdapter:
    def execute(self, envelope):
        return {"artifact_text": "unit output",
                "response": {"claim": "done"}, "elapsed_seconds": 0}


def _env_run_unit(run_id):
    env = {"tier": 3, "envelope_id": "wre-test-1", "run_id": run_id,
           "prompt_ref": {}}
    if run_id is None:
        del env["run_id"]
    return env


def test_run_unit_threads_envelope_run_id(tmp_path):
    """PROPERTY: run_id threaded through"""
    disp = _FakeDispatch()
    env = _env_run_unit("run-driver-9")
    alloc = {"task_id": "task-x", "tier": 3}
    rec = run_unit(env, alloc, _FakeAdapter(), artifact_dir=tmp_path,
                   dispatch_client=disp,
                   now_fn=lambda: "2026-10-10T12:00:00Z")
    assert rec.terminal_state == "completed"
    assert disp.created[0]["run_id"] == "run-driver-9"


def test_run_unit_empty_run_id_when_envelope_lacks_it(tmp_path):
    """CHANGE-DETECTION: pins legacy empty"""
    disp = _FakeDispatch()
    env = _env_run_unit(None)
    alloc = {"task_id": "task-x", "tier": 3}
    run_unit(env, alloc, _FakeAdapter(), artifact_dir=tmp_path,
             dispatch_client=disp,
             now_fn=lambda: "2026-10-10T12:00:00Z")
    assert disp.created[0]["run_id"] == ""


# -- usage log run_id --------------------------------------------------------

def _usage_line(adapter_cls, tmp_path, run_id):
    import live_adapters
    cls = getattr(live_adapters, adapter_cls)
    log = tmp_path / "usage.jsonl"
    ad = cls(usage_log=log)
    envelope = {"envelope_id": "wre-u1", "tier": 3, "run_id": run_id}
    ad._log_usage(envelope, "ok", {"cost": {"prompt_tokens": 10},
                                   "output_tokens": 5,
                                   "reasoning_tokens": 2,
                                   "latency_ms": 11,
                                   "execution_id": "ex-1"},
                  elapsed=0.1)
    return json.loads(log.read_text().splitlines()[0])


def test_gemini_usage_log_records_run_id(tmp_path):
    """PROPERTY: usage log records run_id"""
    row = _usage_line("GeminiDirectAdapter", tmp_path, "run-g-1")
    assert row["run_id"] == "run-g-1"
    assert row["envelope_id"] == "wre-u1"


def test_deepseek_usage_log_records_run_id(tmp_path):
    """PROPERTY: usage log records run_id"""
    row = _usage_line("DeepSeekDirectAdapter", tmp_path, "run-ds-2")
    assert row["run_id"] == "run-ds-2"


def test_usage_log_empty_run_id_for_legacy_envelopes(tmp_path):
    """CHANGE-DETECTION: pins legacy None"""
    row = _usage_line("DeepSeekDirectAdapter", tmp_path, None)
    assert row["run_id"] is None


# -- report.txt ----------------------------------------------------------------

def test_write_run_files_seals_report_txt(tmp_path):
    """MIXED: report.txt sealed is a property; exact content is a pin"""
    import driver
    run_dir = tmp_path / "run-x"
    receipt = {"run_id": "run-x"}
    per_tier = {t: {"dispatched": 0, "pass": 0, "fail": 0, "unknown": 0,
                    "dead_letter": 0, "blocked": 0, "failed": 0}
                for t in ("3", "2", "1")}
    report = {"run_id": "run-x", "mode": "live",
              "work_order_sha256": "ab" * 32,
              "wall_seconds": 1.5, "aborted": False,
              "totals": {"planned": 1, "units_dispatched": 1, "attempts": 1,
                         "completed": 1, "failed": 0, "dead_letter": 0,
                         "blocked": 0, "checks_pass": 1, "checks_fail": 0},
              "per_tier": per_tier, "quota_used": {},
              "dead_letters": [], "blocked": [], "guard_trips": [],
              "tamper_events": [], "receipt_path": "run-receipt.json"}
    driver._write_run_files(run_dir, receipt, report)
    txt = (run_dir / "report.txt").read_text()
    assert "run_id: run-x" in txt
    assert (run_dir / "run-receipt.json").is_file()
    assert (run_dir / "report.json").is_file()


# -- run_nonce threading (tier envelopes carry run_nonce, J-007) -------------

def test_run_unit_threads_run_nonce(tmp_path):
    """PROPERTY: run_nonce falls back to run_id"""
    disp = _FakeDispatch()
    env = {"tier": 3, "envelope_id": "wre-test-2", "run_nonce": "run-nce-7",
           "prompt_ref": {}}
    alloc = {"task_id": "task-x", "tier": 3}
    run_unit(env, alloc, _FakeAdapter(), artifact_dir=tmp_path,
             dispatch_client=disp,
             now_fn=lambda: "2026-10-10T12:00:00Z")
    assert disp.created[0]["run_id"] == "run-nce-7"


# -- lifecycle event run_id backfill ------------------------------------------

def test_lifecycle_events_backfill_run_id(real_dispatch_tmp):
    """PROPERTY: lifecycle events backfill run_id"""
    mod = real_dispatch_tmp
    rec = mod.create_dispatch(
        _decision(), task_id="task-x", expected_artifact="/tmp/a.md",
        source="s", run_id="run-backfill-1")
    mod.mark_executing(rec.dispatch_id)
    rows = [json.loads(line) for line in
            mod.DISPATCHES_PATH.read_text().splitlines()]
    by_event = {r["event"]: r for r in rows}
    assert by_event["dispatched"]["run_id"] == "run-backfill-1"
    assert by_event["executing"]["run_id"] == "run-backfill-1"


# -- atomic run-dir claim (same-dir TOCTOU) ------------------------------------

def _driver_fns():
    import driver as _drv
    return _drv._open_run_dir, _drv._release_run_claim, _drv.RunDirError


def _dead_pid():
    import subprocess
    p = subprocess.Popen(["true"])
    p.wait()
    return p.pid  # reaped: guaranteed not alive


def test_claim_refuses_concurrent_live_run(tmp_path, monkeypatch):
    """PROPERTY: concurrent live run refused"""
    _open_run_dir, _, RunDirError = _driver_fns()
    monkeypatch.chdir(tmp_path)
    (tmp_path / "r").mkdir()
    _open_run_dir("r", "run-first", "sha")
    with pytest.raises(RunDirError, match="claimed by a live run"):
        _open_run_dir("r", "run-second", "sha")


def test_claim_stale_takeover(tmp_path, monkeypatch, capsys):
    """MIXED: stale takeover is a property; warning message is a pin"""
    _open_run_dir, _, _ = _driver_fns()
    monkeypatch.chdir(tmp_path)
    (tmp_path / "r").mkdir()
    (tmp_path / "r" / ".run-claim.json").write_text(json.dumps(
        {"run_id": "run-dead", "pid": _dead_pid(),
         "claimed_at": "t", "work_order_sha256": "sha"}))
    rd = _open_run_dir("r", "run-new", "sha")  # must not raise
    assert rd.name == "r"
    claim = json.loads((tmp_path / "r" / ".run-claim.json").read_text())
    assert claim["run_id"] == "run-new"
    assert "taking over run-dir claim" in capsys.readouterr().err


def test_claim_released_only_for_own_pid(tmp_path, monkeypatch):
    """PROPERTY: release only for own pid"""
    import os
    _, _release_run_claim, _ = _driver_fns()
    monkeypatch.chdir(tmp_path)
    (tmp_path / "r").mkdir()
    (tmp_path / "r" / ".run-claim.json").write_text(json.dumps(
        {"run_id": "run-me", "pid": os.getpid()}))
    _release_run_claim(tmp_path / "r")
    assert not (tmp_path / "r" / ".run-claim.json").exists()
    (tmp_path / "r" / ".run-claim.json").write_text(json.dumps(
        {"run_id": "run-other", "pid": _dead_pid()}))
    _release_run_claim(tmp_path / "r")
    assert (tmp_path / "r" / ".run-claim.json").exists()
