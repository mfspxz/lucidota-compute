"""PIPE-006/PIPE-010 -- flag matrix for run_pipeline_cycle. 0 provider calls.

off / unset / enforced x kill -> the correct path each:
  off, unset, bad value, or kill => legacy no-op (legacy path untouched)
  enforced (no kill)             => the minimal pipeline loop runs
  shadow                        => legacy path for dispatch (enforced loop
                                   does NOT run) AND the shadow plan builder
                                   produces evidence plans per burn cycle
                                   (SPEC/11-migration.md section 4 Phase 1:
                                   shadow = observe + plan; the old
                                   shadow=>legacy-no-op pin contradicted the
                                   migration spec and was replaced by
                                   PIPE-010).

Flag env vars are read at call time, never cached (SPEC/11-migration.md 3).
Test names and constants stay short: the secret-scrub pre-commit hook flags
long high-entropy identifiers.
"""

from __future__ import annotations

import sys
import types
from pathlib import Path

import pytest

_COMPUTE = Path(__file__).resolve().parent.parent
if str(_COMPUTE) not in sys.path:
    sys.path.insert(0, str(_COMPUTE))

import flags  # noqa: E402
import burn  # noqa: E402
import shadow  # noqa: E402

WO_TEXT = """Objective: Exercise the pipeline flag matrix.

Development rules:
- Keep it deterministic.
- No provider calls.

Goal 1 [inspect]: Inspect the flag contract.
Done-When: flags documented

Goal 2 [implement]: Wire the enforced entry point.
Depends-On: 1
Done-When: enforced cycle completes
"""


class FakeDispatch:
    """In-memory stand-in for compute/dispatch.py. No disk, no network."""

    def __init__(self):
        self.created = []
        self.completed = []
        self.failed = []
        self._seq = 0

    def create_dispatch(self, decision, task_id="",
                        expected_artifact="", deadline_seconds=0,
                        source="", run_id=""):
        self._seq += 1
        dispatch_id = f"dsp-t{self._seq:04d}"
        self.created.append({"dispatch_id": dispatch_id,
                             "task_id": task_id})
        return types.SimpleNamespace(dispatch_id=dispatch_id)

    def mark_executing(self, dispatch_id):
        pass

    def complete_dispatch(self, dispatch_id, artifact_path,
                          verification=None):
        assert Path(artifact_path).is_file()
        receipt = {"receipt_id": f"dcpt-t{dispatch_id}",
                   "dispatch_id": dispatch_id, "status": "completed"}
        self.completed.append(receipt)
        return receipt

    def fail_dispatch(self, dispatch_id, reason):
        self.failed.append({"dispatch_id": dispatch_id, "reason": reason})


class FakeAdapter:
    """Deterministic fake provider adapter. 0 provider calls."""

    def execute(self, envelope):
        return {"artifact_text": "matrix artifact",
                "response": None, "elapsed_seconds": 0}


def _wo(tmp_path):
    p = tmp_path / "wo.txt"
    p.write_text(WO_TEXT, encoding="utf-8")
    return p


def _env(monkeypatch, mode=None, kill=None):
    monkeypatch.delenv("PIPELINE_MODE", raising=False)
    monkeypatch.delenv("PIPELINE_KILL", raising=False)
    if mode is not None:
        monkeypatch.setenv("PIPELINE_MODE", mode)
    if kill is not None:
        monkeypatch.setenv("PIPELINE_KILL", kill)


def test_mode_off_means_legacy(tmp_path, monkeypatch):
    # MIXED: off->legacy path (PROPERTY); exact flags dict pin (CHANGE-DETECTION)
    _env(monkeypatch, mode="off")
    r = burn.run_pipeline_cycle(_wo(tmp_path),
                                dispatch_client=FakeDispatch(),
                                run_dir=tmp_path / "run")
    assert r["path"] == "legacy"
    assert r["flags"] == {"mode": "off", "killed": False, "source": "env"}
    assert not (tmp_path / "run").exists()


def test_mode_unset_means_legacy(tmp_path, monkeypatch):
    # MIXED: unset->legacy (PROPERTY); flags mode pin (CHANGE-DETECTION)
    _env(monkeypatch)
    r = burn.run_pipeline_cycle(_wo(tmp_path),
                                dispatch_client=FakeDispatch(),
                                run_dir=tmp_path / "run")
    assert r["path"] == "legacy"
    assert r["flags"]["mode"] == "off"


def test_shadow_plans_not_dispatch(tmp_path, monkeypatch):
    # MIXED: shadow=observe+plan, enforced loop not run (PROPERTY); exact plan field pins (CHANGE-DETECTION)
    # PIPE-010 replaces the old shadow=>legacy-no-op pin. Migration
    # 11-migration.md section 4 Phase 1 is normative: shadow = observe +
    # plan. The enforced loop must NOT run (dispatch untouched), and the
    # shadow plan builder must produce evidence plans. 0 provider calls.
    _env(monkeypatch, mode="shadow")
    r = burn.run_pipeline_cycle(_wo(tmp_path),
                                dispatch_client=FakeDispatch(),
                                run_dir=tmp_path / "run")
    assert r["path"] == "legacy"
    assert r["flags"]["mode"] == "shadow"
    assert not (tmp_path / "run").exists()
    plan = shadow.build_shadow_plan(
        queue_records=[{"task_id": "t-001", "task_class": "audit"}],
        quota_observation={"nvidia_paused": True},
        govern_fn=lambda p: {"allowed": True,
                             "governor_receipt_ref": "gov-t1",
                             "reason_code": "ALLOW"},
        cycle=1, window_id="w-pin",
        plans_path=tmp_path / "plans.jsonl",
        shadow_log_dir=tmp_path / "shq")
    assert plan["mode"] == "shadow"
    assert len(plan["allocations"]) == 1
    assert plan["allocations"][0]["queue_task_id"] == "t-001"
    assert (tmp_path / "plans.jsonl").is_file()


def test_mode_bad_value_means_legacy(tmp_path, monkeypatch):
    # MIXED: bad value->legacy (PROPERTY); mode()=="off" pin (CHANGE-DETECTION)
    _env(monkeypatch, mode="sometimes")
    assert flags.mode() == "off"
    r = burn.run_pipeline_cycle(_wo(tmp_path),
                                dispatch_client=FakeDispatch(),
                                run_dir=tmp_path / "run")
    assert r["path"] == "legacy"


@pytest.mark.parametrize("mode", ["off", "shadow", "enforced"])
def test_kill_overrides_any_mode(tmp_path, monkeypatch, mode):
    # MIXED: kill overrides (PROPERTY); exact flags dict pin (CHANGE-DETECTION)
    _env(monkeypatch, mode=mode, kill="1")
    assert flags.killed() is True
    assert flags.enabled() is False
    r = burn.run_pipeline_cycle(_wo(tmp_path),
                                dispatch_client=FakeDispatch(),
                                run_dir=tmp_path / "run")
    assert r["path"] == "legacy"
    assert r["flags"]["killed"] is True
    assert not (tmp_path / "run").exists()


def test_kill_truthy_spellings(tmp_path, monkeypatch):
    # CHANGE-DETECTION: pins truthy/falsy spellings; update freely on behavior change; never cite as proof
    for v in ("1", "true", "yes", "TRUE", " Yes "):
        _env(monkeypatch, mode="enforced", kill=v)
        assert flags.killed() is True, v
    for v in ("0", "no", "", "off"):
        _env(monkeypatch, mode="enforced", kill=v)
        assert flags.killed() is False, v


def test_flags_read_at_call_time(monkeypatch):
    # CHANGE-DETECTION: pins flag semantics; update freely on behavior change; never cite as proof
    _env(monkeypatch)
    assert flags.mode() == "off"
    monkeypatch.setenv("PIPELINE_MODE", "enforced")
    assert flags.mode() == "enforced"
    assert flags.enabled() is True
    monkeypatch.setenv("PIPELINE_KILL", "1")
    assert flags.enabled() is False
    monkeypatch.delenv("PIPELINE_KILL")
    monkeypatch.setenv("PIPELINE_MODE", "shadow")
    assert flags.enabled() is False
    assert flags.mode() == "shadow"


def test_enforced_runs_pipeline(tmp_path, monkeypatch):
    # MIXED: enforced->pipeline path (PROPERTY); exact partition/count pins (CHANGE-DETECTION)
    _env(monkeypatch, mode="enforced")
    disp = FakeDispatch()
    r = burn.run_pipeline_cycle(
        _wo(tmp_path), adapter=FakeAdapter(), dispatch_client=disp,
        run_dir=tmp_path / "run", now_fn=lambda: "2026-10-09T12:00:00Z")
    assert r["path"] == "pipeline"
    assert r["flags"] == {"mode": "enforced", "killed": False,
                          "source": "env"}
    receipt = r["receipt"]
    assert receipt["flags"]["mode"] == "enforced"
    assert receipt["partition"] == {"t3_units": 1, "t2_bundles": 1}
    c = receipt["counts"]
    assert c["waves"] >= 2           # T3 wave then T2 wave (+T1 wave)
    assert c["attempts"] == 3        # 1xT3 + 1xT2 + 1xT1, no retries
    assert c["passed"] == 3
    assert c["failed"] == 0 and c["retried"] == 0
    assert c["dead_letter"] == 0 and c["blocked"] == 0
    assert receipt["terminal_refs"], "checks must terminal-gate T2/T1"
    assert (tmp_path / "run" / "cycle-receipt.json").is_file()
    assert len(disp.completed) == 3
    assert disp.failed == []


def test_enforced_missing_wo_legacy(tmp_path, monkeypatch):
    # MIXED: missing WO->legacy (PROPERTY); "error" in r pin (CHANGE-DETECTION)
    _env(monkeypatch, mode="enforced")
    r = burn.run_pipeline_cycle(tmp_path / "nope.txt",
                                dispatch_client=FakeDispatch(),
                                run_dir=tmp_path / "run")
    assert r["path"] == "legacy"
    assert "error" in r


def test_enforced_bad_wo_raises(tmp_path, monkeypatch):
    _env(monkeypatch, mode="enforced")
    p = tmp_path / "bad.txt"
    p.write_text("not a work order at all", encoding="utf-8")
    with pytest.raises(burn.PipelineWorkorderError):
        burn.run_pipeline_cycle(p, dispatch_client=FakeDispatch(),
                                run_dir=tmp_path / "run")
