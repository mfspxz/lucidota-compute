"""Red-team cycle 10: C7C-001 regression depth, driver adapter matrix,
adversarial quota states, rule-grammar hostiles, 2-process envelope chain.

0 provider calls. Tmp files only -- never the real trust files.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import subprocess
import sys
import threading
from pathlib import Path

import pytest

import integrity as integ
import allocate
import driver_guards as dg
import workorder as wo_mod
from driver import (
    _load_cli_adapter,
    AdapterSpecError,
    EXIT_RUN_FAILED,
    main as driver_main,
)

import shadow

COMPUTE_DIR = Path(integ.__file__).resolve().parent

WO = """Objective: Sample driver test order.

Development rules:
- Production code only.

Goal 1 [inspect]: Inspect the sample widget.
Done-When: inventory recorded

Goal 2 [implement]: Implement the sample widget.
Group: sample
Done-When: widget implemented
"""


def _wo_file(tmp_path, text=WO):
    p = tmp_path / "wo.txt"
    p.write_text(text, encoding="utf-8")
    return str(p)


# ------------------------------------------------------------------
# A. C7C-001 regression depth
# ------------------------------------------------------------------

def test_10a_verify_under_excl_lock(tmp_path):
    """verify_chain/chain_info called while THIS process holds the
    exclusive sidecar lock (recovery.reanchor_suffix pattern) must
    complete -- the shared-lock acquisition skips instead of
    self-deadlocking. Deadlock fails closed via join timeout."""
    p = tmp_path / "c.jsonl"
    for i in range(5):
        integ.append_chained(p, {"tag": "r", "i": i})
    outcome = {}

    def _reader():
        lock = integ._locked(p)
        try:
            outcome["verify"] = integ.verify_chain(p)
            outcome["info"] = integ.chain_info(p)
        finally:
            lock.close()

    t = threading.Thread(target=_reader, daemon=True)
    t.start()
    t.join(15)
    assert not t.is_alive(), "DEADLOCK: verify under held exclusive lock"
    assert outcome["verify"] == (True, -1)
    assert outcome["info"]["ok"] is True


def test_10a_verify_xproc_during_append(tmp_path):
    """Cross-process: a real subprocess appends while this process
    verifies in a loop. With LOCK_SH on the sidecar, every verify must
    see only complete lines -- (True, -1) every time, never a torn
    tail reported as corruption."""
    p = tmp_path / "c.jsonl"
    stop = tmp_path / "stop"
    for i in range(5):
        integ.append_chained(p, {"tag": "r", "i": i})
    child_src = (
        "import sys; sys.path.insert(0, %r); "
        "import integrity as integ; "
        "from pathlib import Path; "
        "p = Path(%r); stop = Path(%r); i = 0; "
        "while not stop.exists(): "
        "    integ.append_chained(p, {'tag': 'hot', 'i': i}); i += 1"
    ) % (str(COMPUTE_DIR), str(p), str(stop))
    proc = subprocess.Popen([sys.executable, "-c", child_src],
                            cwd=str(COMPUTE_DIR))
    try:
        bad = []
        for _ in range(150):
            ok, lineno = integ.verify_chain(p)
            if not ok:
                bad.append(lineno)
        assert not bad, f"spurious corruption reports at lines {bad[:5]}"
    finally:
        stop.write_text("x")
        proc.wait(timeout=30)
    ok, _ = integ.verify_chain(p)
    assert ok


def test_10a_sidecar_registry_cleanup(tmp_path):
    """The held-exclusive registry drains on close: no leak across
    lock/unlock cycles, and double close is safe."""
    p = tmp_path / "c.jsonl"
    p.write_text("", encoding="utf-8")
    assert integ._exclusive_sidecars == set()
    for _ in range(3):
        lock = integ._locked(p)
        assert len(integ._exclusive_sidecars) == 1
        lock.close()
        lock.close()  # idempotent
        assert integ._exclusive_sidecars == set()
    # A shared lock on a free path acquires and releases cleanly.
    sh = integ._locked_shared(p)
    sh.close()
    assert integ.verify_chain(p) == (True, -1)


# ------------------------------------------------------------------
# B. Driver --adapter / --provider matrix abuse
# ------------------------------------------------------------------

class _NoExecute:
    pass


class _NonCallableExecute:
    execute = 42


class _GoodAdapter:
    def execute(self, envelope):
        return {"ok": True}


def test_10b_adapter_bad_specs():
    """Malformed specs -> AdapterSpecError (plain), never an import of
    something unintended. Empty/None -> None (live then errors plainly)."""
    assert _load_cli_adapter(None) is None
    assert _load_cli_adapter("") is None
    for spec in ("no-colon", "a:b:c", ":Cls", "mod:", ":", "   "):
        with pytest.raises(AdapterSpecError):
            _load_cli_adapter(spec)


def test_10b_adapter_import_failures():
    """Hostile but legal-looking specs: missing module/class, and
    callables with dangerous-or-throwing nullary construction."""
    with pytest.raises(AdapterSpecError):
        _load_cli_adapter("no.such.module:Cls")
    with pytest.raises(AdapterSpecError):
        _load_cli_adapter(f"{__name__}:NoSuchClass")
    # os.system() takes no args -> TypeError -> plain error, no exec.
    with pytest.raises(AdapterSpecError):
        _load_cli_adapter("os:system")
    # sys.exit raises SystemExit (BaseException) -> converted, no exit.
    with pytest.raises(AdapterSpecError):
        _load_cli_adapter("sys:exit")
    # builtins.eval() with no args -> TypeError -> plain error.
    with pytest.raises(AdapterSpecError):
        _load_cli_adapter("builtins:eval")


def test_10b_adapter_contract():
    # MIXED: adapter contract (PROPERTY); exact {'ok': True} dict pin (CHANGE-DETECTION)
    """A class without execute, or with a non-callable execute, is a
    plain spec error -- never a late AttributeError mid-dispatch."""
    with pytest.raises(AdapterSpecError):
        _load_cli_adapter(f"{__name__}:_NoExecute")
    with pytest.raises(AdapterSpecError):
        _load_cli_adapter(f"{__name__}:_NonCallableExecute")
    adapter = _load_cli_adapter(f"{__name__}:_GoodAdapter")
    assert callable(adapter.execute)
    assert adapter.execute({}) == {"ok": True}


def test_10b_live_needs_adapter(tmp_path, capsys):
    """--live with no --adapter is a plain error (exit 1), never a
    silent dry-run."""
    rc = driver_main(["--live", _wo_file(tmp_path)])
    assert rc == EXIT_RUN_FAILED
    err = capsys.readouterr().err
    assert "adapter" in err.lower()


def test_10b_provider_hostile_labels(tmp_path, monkeypatch):
    """--provider is a plan label: huge / unicode / traversal strings
    must be deterministic and crash-free, never interpreted."""
    monkeypatch.chdir(tmp_path)  # --run-dir must resolve inside CWD
    from driver import plan_dry_run
    sha = hashlib.sha256(WO.encode("utf-8")).hexdigest()
    labels = ["x" * 100_000, "nvidia-\U0001F480", "../../etc",
              "gemini\0direct"]
    for i, label in enumerate(labels):
        # CLI path: exit 0, no crash, no interpretation.
        rc = driver_main(["--dry-run", "--provider", label,
                          _wo_file(tmp_path), "--run-dir", f"r-{i}"])
        assert rc == 0, f"provider={label[:20]!r} crashed"
        # Plan layer: the label is data, deterministic across runs.
        p1 = plan_dry_run(WO, sha, "run-1", label)["provider_plan_used"]
        p2 = plan_dry_run(WO, sha, "run-2", label)["provider_plan_used"]
        assert p1 == p2
        assert all(t["provider"] == label for t in p1.values())


# ------------------------------------------------------------------
# C. Adversarial quota states (C10-001)
# ------------------------------------------------------------------

def _nvidia_pool(**kw):
    pool = {"profile_id": "nvidia-test", "limit": 39,
            "held": 0, "consumed": 0}
    pool.update(kw)
    return pool


def _coord_with(pool):
    coord = allocate.QuotaCoordinator(
        pools={"nvidia-test": pool, "gemini-test": _nvidia_pool(
            **{"profile_id": "gemini-test"})})
    return coord


@pytest.mark.parametrize("kw", [
    {"limit": 0}, {"limit": -3}, {"held": -1}, {"consumed": -2},
    {"held": float("nan")}, {"consumed": float("nan")},
    {"limit": float("nan")}, {"limit": float("inf")},
    {"held": float("inf")}, {"held": "5"}, {"held": True},
    {"consumed": None},
])
def test_10c_band_guard_degraded(kw):
    """Degraded quota state -> fail-closed pause, utilization None, and
    the report JSON-serializes (no NaN literal leaking into JSONL)."""
    coord = _coord_with(_nvidia_pool(**kw))
    pause = dg.band_pause_report(coord, "nvidia-test")
    assert pause is not None and pause["paused"] is True
    assert pause["utilization"] is None
    assert "fail-closed" in pause["message"]
    text = json.dumps(pause)  # raises on NaN/inf
    assert json.loads(text)["paused"] is True


@pytest.mark.parametrize("kw", [
    {"limit": 0}, {"held": -1}, {"held": float("nan")},
    {"limit": float("inf")}, {"held": "5"},
])
def test_10c_utilization_degraded(kw):
    """utilization() on degraded state raises the plain AllocatorError,
    never ZeroDivisionError/TypeError and never returns NaN."""
    coord = _coord_with(_nvidia_pool(**kw))
    guard = dg.QuotaGuard(coordinator=coord)
    with pytest.raises(allocate.AllocatorError):
        guard.utilization("nvidia-test")


def test_10c_huge_values_saturate():
    """Huge finite ints are not 'degraded': they saturate the guard
    deterministically instead of crashing or wrapping."""
    coord = _coord_with(_nvidia_pool(held=10**30, limit=10**30))
    pause = dg.band_pause_report(coord, "nvidia-test")
    assert pause["paused"] is True
    assert pause["utilization"] == 1.0
    coord2 = _coord_with(_nvidia_pool(held=0, limit=10**30))
    assert dg.band_pause_report(coord2, "nvidia-test") is None


# ------------------------------------------------------------------
# D. Work-order rule-grammar hostile inputs
# ------------------------------------------------------------------

def _rules(text):
    order, errors = wo_mod.parse_workorder(text)
    rules = order.development_rules if order else []
    return rules, errors


def test_10d_rule_grammar_hostiles():
    """Rule lines: CR stripped, empty/malformed named exactly, oversize
    rejected, goal-like text mid-rule stays a rule, NUL pinned verbatim."""
    base = "Objective: O.\n\nDevelopment rules:\n%s\n\nGoal 1 [x]: X.\nDone-When: d\n"
    rules, errors = _rules(base % "- rule\r")
    assert rules == ["rule"] and not errors
    _, errors = _rules(base % "- ")
    assert any("empty rule line" in e for e in errors)
    _, errors = _rules(base % "-")
    assert any("malformed rule line" in e for e in errors)
    _, errors = _rules(base % ("- " + "r" * 5000))
    assert any("exceed" in e for e in errors)
    rules, errors = _rules(base % "- see Goal 3 for details")
    assert rules == ["see Goal 3 for details"] and not errors
    rules, errors = _rules(base % "- a\x00b")
    assert rules == ["a\x00b"]  # pinned: verbatim, JSON-safe
    json.dumps({"rules": rules})


# ------------------------------------------------------------------
# E. Envelope prev_hash chain, interleaved writers, two processes
# ------------------------------------------------------------------

def test_10e_two_process_chain(tmp_path):
    """Two processes appending prev_hash-chained envelopes concurrently:
    the chain must stay fork-free (every prev == previous seal, all
    seals unique)."""
    p = tmp_path / "env.jsonl"
    child_py = tmp_path / "child.py"
    # NOTE: bare-module convention -- the suite runs from inside
    # pipeline/, so the child imports shadow the same way.
    child_py.write_text(
        "import sys\n"
        f"sys.path.insert(0, {str(COMPUTE_DIR / 'pipeline')!r})\n"
        "import shadow\n"
        "import hashlib\n"
        f"p = {str(p)!r}\n"
        "n = int(sys.argv[1])\n"
        "def build(prev):\n"
        "    s = hashlib.sha256(('s' + str(prev)).encode()).hexdigest()\n"
        "    return {'seal': s, 'prev': prev}\n"
        "for _ in range(n):\n"
        "    shadow._append_with_tail(p, 'seal', build)\n",
        encoding="utf-8")
    procs = [subprocess.Popen([sys.executable, str(child_py), "25"],
                              cwd=str(COMPUTE_DIR)) for _ in range(2)]
    for proc in procs:
        proc.wait(timeout=60)
        assert proc.returncode == 0
    recs = [json.loads(line) for line in
            p.read_text(encoding="utf-8").splitlines() if line.strip()]
    assert len(recs) == 50
    seals = [r["seal"] for r in recs]
    assert len(set(seals)) == 50, "chain fork: duplicate seal"
    assert recs[0]["prev"] == "GENESIS"
    for prev_rec, rec in zip(recs, recs[1:]):
        assert rec["prev"] == prev_rec["seal"], "chain fork: prev mismatch"
