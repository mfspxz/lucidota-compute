"""Fold-file separation regression tests.

Two writers shared one file (trial 5): the burn engine's synthetic dispatch
fold wrote actuals into dispatch.py's supervision event log
(dispatches.jsonl). The supervision fold (_fold_state) is keyed on
dispatch_id and KeyError'd on the 2,599 foreign records. The separation:

  - burn._append_dispatch_fold writes ONLY to dispatch-fold.jsonl
  - shadow.actuals_from_dispatch_fold reads dispatch-fold.jsonl by default
  - dispatch._fold_state skips records lacking dispatch_id (legacy
    trial-5 records are append-only evidence and cannot be removed)
"""
from __future__ import annotations

import inspect
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import burn  # noqa: E402
import importlib.util as _ilu  # noqa: E402


def _load_supervision_dispatch():
    # Same shadowing hazard as pipeline/worker.py: pipeline/dispatch.py may
    # already own sys.modules["dispatch"]. Load compute/dispatch.py by file
    # location under a private name.
    cdir = Path(__file__).resolve().parent.parent
    spec = _ilu.spec_from_file_location("_supervision_dispatch_test",
                                       cdir / "dispatch.py")
    mod = _ilu.module_from_spec(spec)
    sys.modules["_supervision_dispatch_test"] = mod
    spec.loader.exec_module(mod)
    return mod


D = _load_supervision_dispatch()  # noqa: E402  (compute/dispatch.py)
import shadow  # noqa: E402


def test_fold_paths_are_separate_files():
    """CHANGE-DETECTION: pins exact fold file names"""
    assert burn.DISPATCH_FOLD_PATH.name == "dispatch-fold.jsonl"
    assert shadow.DISPATCH_FOLD_PATH.name == "dispatch-fold.jsonl"
    assert D.DISPATCHES_PATH.name == "dispatches.jsonl"
    assert burn.DISPATCH_FOLD_PATH != D.DISPATCHES_PATH


def test_fold_writer_never_touches_supervision_log(tmp_path, monkeypatch):
    """CHANGE-DETECTION: pins writer separation"""
    fold = tmp_path / "dispatch-fold.jsonl"
    monkeypatch.setattr(burn, "DISPATCH_FOLD_PATH", fold)
    burn._append_dispatch_fold({"event": "dispatched", "task_id": "t-sep-1",
                                "source": "synthetic-dispatch"})
    rows = [json.loads(l) for l in
            fold.read_text(encoding="utf-8").splitlines() if l.strip()]
    assert len(rows) == 1 and rows[0]["task_id"] == "t-sep-1"
    # The supervision event log path must not be created or written.
    assert not (tmp_path / "dispatches.jsonl").exists()


def test_fold_reader_defaults_to_fold_file():
    """CHANGE-DETECTION: pins reader default"""
    sig = inspect.signature(shadow.actuals_from_dispatch_fold)
    default = sig.parameters["dispatches_path"].default
    assert default == shadow.DISPATCH_FOLD_PATH
    assert default.name == "dispatch-fold.jsonl"


def test_supervision_fold_skips_foreign_records(tmp_path, monkeypatch):
    """CHANGE-DETECTION: pins foreign-record skipping"""
    log = tmp_path / "dispatches.jsonl"
    real = {"event": "dispatched", "dispatch_id": "dsp-real-1",
            "task_id": "t-1", "source": "test", "decision_hash": "h"}
    foreign = {"event": "dispatched", "task_id": "t-synth",
               "source": "synthetic-dispatch", "slot_id": "s1",
               "at": "2026-10-09T12:00:00Z"}  # no dispatch_id: legacy fold
    log.write_text("\n".join(json.dumps(r, sort_keys=True)
                             for r in (real, foreign)) + "\n",
                   encoding="utf-8")
    monkeypatch.setattr(D, "DISPATCHES_PATH", log)
    state = D._fold_state()  # must not raise KeyError
    assert set(state) == {"dsp-real-1"}
    assert state["dsp-real-1"]["task_id"] == "t-1"
    assert state["dsp-real-1"]["status"] == "dispatched"
