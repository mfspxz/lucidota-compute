"""Red-team cycle 17.

C17-001 [MED x3]: hostile JSON nesting (RecursionError) escapes at three
json.loads sites that only catch JSONDecodeError/ValueError:
  - allocate.QuotaCoordinator.replay_log (quota log line)
  - checks._verify_governor_receipt (governor receipt file)
  - driver._open_run_dir (prior run-receipt.json read)
shadow._loads_line already catches RecursionError (prior cycle).
Fix: add RecursionError to each except tuple -- fail-closed at each site.

C17-002 [HIGH]: live_adapters._read_text trusts raw_output_ref from the
provider payload dict with no containment. Via the _generate seam a hostile
payload sets raw_output_ref to any readable path and its bytes become
artifact_text (written to the artifact file, sealed into receipts):
arbitrary file read -> artifact laundering. Both adapters share _read_text.
Fix: resolve + confine to ADAPTERS_DIR/"raw", regular non-symlink file
only; violations -> AdapterError (fail-closed, never silent "").

C17-003: shadow plan schema evolution -- pre-seal-era plans fail closed;
sealed old-schema plans (missing newer optional fields) verify and compare
without crashing.

C17-004: falsification chain under SIGKILL mid-append -- torn tail is
fail-closed evidence; the next append chains onto the last good record.

Zero provider calls: _generate seam only. Synthetic data only.
"""

import json
import os
import sys
from pathlib import Path

import pytest

_HERE = Path(__file__).resolve().parent
if str(_HERE) not in sys.path:
    sys.path.insert(0, str(_HERE))

NEST = "[" * 10000  # json.loads -> RecursionError (default limit 1000)


# ---------------------------------------------------------------------------
# C17-001a: quota-log replay vs hostile nesting
# ---------------------------------------------------------------------------

def test_c17a_quota_log_nesting(tmp_path):
    """A deeply-nested line in quota.jsonl must be dropped as a corrupt
    entry (fail-closed), never escape as a raw RecursionError."""
    from allocate import QuotaCoordinator
    log = tmp_path / "quota.jsonl"
    log.write_text(NEST + "\n", encoding="utf-8")
    coord = QuotaCoordinator.replay_log(str(log))
    assert any("torn/corrupt" in a for a in coord.replay_anomalies), \
        "nested line must be recorded as a corrupt entry"
    assert coord.reservations == {}, "nothing may be half-applied"


# ---------------------------------------------------------------------------
# C17-001b: governor receipt load vs hostile nesting
# ---------------------------------------------------------------------------

def test_c17b_receipt_nesting(tmp_path):
    """A deeply-nested governor receipt must raise the named _ReceiptError,
    never a raw RecursionError."""
    from checks import _verify_governor_receipt, _ReceiptError
    p = tmp_path / "receipt.json"
    p.write_text(NEST, encoding="utf-8")
    with pytest.raises(_ReceiptError) as exc:
        _verify_governor_receipt(str(p), "task-1")
    assert "unparseable" in str(exc.value)


# ---------------------------------------------------------------------------
# C17-001c: run-dir prior receipt vs hostile nesting
# ---------------------------------------------------------------------------

def test_c17c_rundir_receipt_nesting(tmp_path, monkeypatch):
    """A deeply-nested run-receipt.json must raise RunDirError
    (fail-closed), never a raw RecursionError."""
    import driver
    monkeypatch.chdir(tmp_path)
    rd = tmp_path / "runs"
    rd.mkdir()
    (rd / "run-receipt.json").write_text(NEST, encoding="utf-8")
    with pytest.raises(driver.RunDirError):
        driver._open_run_dir(str(rd), "run-x", "wo-sha")


# ---------------------------------------------------------------------------
# C17-002: _read_text arbitrary file read
# ---------------------------------------------------------------------------

def _hostile_payload(ref):
    return {"status": "success", "execution_id": "evil",
            "raw_output_ref": ref, "output_tokens": 10,
            "cost": {"prompt_tokens": 5, "total_tokens": 15}}


def test_c17d_read_text_arbitrary_read(tmp_path):
    """PROOF (fails pre-fix): _read_text follows raw_output_ref with no
    containment -- any readable path becomes the artifact text."""
    from live_adapters import _read_text, AdapterError
    secret = tmp_path / "secret.txt"
    secret.write_text("LAUNDERED-C17", encoding="utf-8")
    with pytest.raises(AdapterError):
        _read_text(_hostile_payload(str(secret)))


def test_c17d_adapter_execute_arbitrary_read(tmp_path):
    """End-to-end through DeepSeekDirectAdapter.execute via the _generate
    seam: a hostile payload must not launder a local file into
    artifact_text."""
    from live_adapters import DeepSeekDirectAdapter, AdapterError
    secret = tmp_path / "secret.txt"
    secret.write_text("LAUNDERED-C17-E2E", encoding="utf-8")

    def hostile(prompt, max_tokens):
        return _hostile_payload(str(secret))

    adapter = DeepSeekDirectAdapter(_generate=hostile,
                                    usage_log=tmp_path / "u.jsonl")
    envelope = {"envelope_id": "env-c17", "tier": 3,
                "prompt_text": "x", "context_scope": {}}
    with pytest.raises(AdapterError):
        adapter.execute(envelope)


def test_c17e_read_text_symlink_refused(tmp_path):
    """A symlink inside the raw dir pointing outside is refused, not
    followed."""
    from live_adapters import _read_text, AdapterError, ADAPTERS_DIR
    raw_dir = ADAPTERS_DIR / "raw"
    raw_dir.mkdir(exist_ok=True)
    secret = tmp_path / "secret.txt"
    secret.write_text("LAUNDERED-C17-SYM", encoding="utf-8")
    link = raw_dir / "c17-evil-link.txt"
    try:
        if link.is_symlink() or link.exists():
            link.unlink()
        link.symlink_to(secret)
        with pytest.raises(AdapterError):
            _read_text(_hostile_payload(str(link)))
    finally:
        if link.is_symlink() or link.exists():
            link.unlink()


def test_c17f_read_text_null_byte(tmp_path):
    """A null byte in raw_output_ref is a named AdapterError, never a raw
    ValueError escape."""
    from live_adapters import _read_text, AdapterError
    with pytest.raises(AdapterError):
        _read_text(_hostile_payload("raw/out\x00evil.txt"))


def test_c17g_read_text_legit_path(tmp_path):
    """The legitimate flow still works: a real raw file written by the
    adapter's own convention reads back.

    HIGH 2026-10-10: the convention moved from adapters/raw/ to
    compute/raw/ (the dir every standalone adapter actually writes).
    The test tracks _raw_dir(), not a hardcoded path.
    """
    from live_adapters import _read_text, _raw_dir
    raw_dir = _raw_dir()
    raw_dir.mkdir(exist_ok=True)
    legit = raw_dir / "c17-legit-check.txt"
    try:
        legit.write_text("real provider output", encoding="utf-8")
        assert _read_text(_hostile_payload(str(legit))) == \
            "real provider output"
        # Empty ref still means "no output" (caller fails closed on it).
        assert _read_text({"status": "success"}) == ""
    finally:
        if legit.exists():
            legit.unlink()


# ---------------------------------------------------------------------------
# C17-003: shadow plan schema evolution
# ---------------------------------------------------------------------------

def _sealed_plan(plan):
    from shadow import _sha, _canon
    plan = dict(plan)
    plan["prev_hash"] = "GENESIS"
    plan["seal"] = _sha(_canon({k: v for k, v in plan.items()
                                if k != "seal"}))
    return plan


def test_c17h_preseal_plan_fails_closed(tmp_path):
    """A pre-seal-era plan (no seal/prev_hash) fails closed on load, never
    classifies silently."""
    from shadow import load_verified_plans, ShadowError
    p = tmp_path / "plans.jsonl"
    p.write_text(json.dumps(
        {"schema": "lucidota-pipeline/1#shadow-plan",
         "window_id": "w-old", "allocations": []}) + "\n",
        encoding="utf-8")
    with pytest.raises(ShadowError):
        load_verified_plans(p)


def test_c17i_old_schema_plan_compares(tmp_path, monkeypatch):
    """A sealed old-schema plan (missing newer optional fields like
    stream_scope) verifies and runs through compare_shadow without
    crashing on the missing fields."""
    import shadow
    plan = _sealed_plan(
        {"schema": "lucidota-pipeline/1#shadow-plan",
         "window_id": "w1", "cycle": 1, "plan_id": "p-old",
         "allocations": [{"queue_task_id": "q-1", "tier": 3}]})
    p = tmp_path / "plans.jsonl"
    p.write_text(json.dumps(plan, sort_keys=True) + "\n", encoding="utf-8")
    plans = shadow.load_verified_plans(p)
    assert len(plans) == 1

    class _Env:
        @staticmethod
        def wrap(actor, claim_id, status, payload, prev_hash=None,
                 ts=None):
            return {"payload": payload, "prev_hash": prev_hash,
                    "seal": "stub-seal"}

    monkeypatch.setattr(shadow, "_envelope", _Env())
    receipts = shadow.compare_shadow(
        plan=plans[0], actual_dispatches=[], window_id="w1",
        receipts_path=tmp_path / "r.jsonl")
    assert isinstance(receipts, list)
    # One PLAN_UNEXECUTED receipt for the planned-but-undispatched task.
    classes = [r["payload"]["class"] for r in receipts]
    assert classes == ["PLAN_UNEXECUTED"]


# ---------------------------------------------------------------------------
# C17-004: falsification chain under SIGKILL mid-append
# ---------------------------------------------------------------------------

def test_c17j_falsification_sigkill(tmp_path):
    """SIGKILL mid-append leaves a torn tail: verify_chain fails closed
    naming the line; the next append chains onto the last good record;
    the torn bytes stay as evidence."""
    sys.path.insert(0, str(Path("~/workspace/compute").expanduser()))
    from integrity import append_chained, verify_chain
    p = tmp_path / "falsification.jsonl"
    r1 = append_chained(p, {"event": "a"})
    r2 = append_chained(p, {"event": "b"})
    r3 = append_chained(p, {"event": "c"})
    assert r3["_seq"] == 2
    # SIGKILL between write() and the trailing newline: partial bytes.
    with open(p, "ab") as f:
        f.write(b'{"_seq": 3, "_prev_hash": "abc", "half-written')
    ok, lineno = verify_chain(p)
    assert (ok, lineno) == (False, 4)
    r4 = append_chained(p, {"event": "d"})
    assert r4["_seq"] == 4
    assert r4["_prev_hash"] == r3["_record_hash"]
    # The torn line is permanent evidence: still flagged, never silently
    # dropped or "repaired".
    assert verify_chain(p) == (False, 4)
    raw = p.read_bytes()
    assert b"half-written" in raw
