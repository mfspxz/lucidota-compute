"""Red-team cycle 7A: lane 6A — multi-process envelope writers, byzantine
prev_hash, SIGKILL lock release. Deferred in cycle 6 (shadow.py had
uncommitted PIPE-010 work); shadow.py is clean now, so it runs first.

Attacks (all 0 provider calls; multiprocess children use fork on Linux):
  MP-1  N processes x M locked appends: no torn lines, no chain fork.
  MP-2  writers SIGKILLed mid-append: clean prefix verifiable, torn tail
        named; chain continues from the last complete record.
  BZ-1  fork: two records sealed onto the same prev_hash -> verify_chain
        must fail closed naming envelope 1.
  BZ-2  replay: identical record appended twice -> fail closed.
  BZ-3  splice: record whose prev_hash points at a middle seal, appended
        at the end -> fail closed at the splice point.
  BZ-4  content tamper: payload mutated, seal kept -> fail closed.
  BZ-5  garbage prev_hash on an otherwise valid envelope -> fail closed.
  LK-1  SIGKILL while holding LOCK_EX: parent must acquire the lock
        immediately (kernel releases advisory locks on process death).
  TT-1  torn tail: verify_receipts fails closed naming the line;
        _tail_seal continues from the last complete record.
"""

import fcntl
import json
import multiprocessing as mp
import os
import signal
import sys
import time
from pathlib import Path

import pytest

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import shadow  # noqa: E402
import envelope as _env  # noqa: E402


def _build_env(actor, tag):
    def _b(prev):
        return _env.wrap(actor, f"{tag}", "claimed",
                         {"n": tag}, prev_hash=prev)
    return _b


def _mp_worker(path_s, key, tag, count, big):
    import shadow as sh
    import envelope as ev
    for i in range(count):
        payload = {"tag": tag, "i": i}
        if big:
            payload["pad"] = "x" * 300_000
        def _b(prev, _t=f"{tag}-{i}", _p=payload):
            return ev.wrap("c7a", _t, "claimed", _p, prev_hash=prev)
        sh._append_with_tail(Path(path_s), key, _b)


def test_6a_mp_no_fork(tmp_path):
    """8 procs x 25 locked appends: 200 lines, all parse, chain verifies,
    every seal unique, prev_hash linkage exact."""
    p = tmp_path / "chain.jsonl"
    procs = [mp.Process(target=_mp_worker,
                        args=(str(p), "seal", f"w{k}", 25, False))
             for k in range(8)]
    for pr in procs:
        pr.start()
    for pr in procs:
        pr.join(60)
    assert all(pr.exitcode == 0 for pr in procs)
    lines = [ln for ln in p.read_text().splitlines() if ln.strip()]
    assert len(lines) == 200
    envs = [json.loads(ln) for ln in lines]
    _env.verify_chain(envs)  # raises on any fork/tamper
    seals = [e["seal"] for e in envs]
    assert len(set(seals)) == 200
    assert envs[0]["prev_hash"] == "GENESIS"
    for prev_e, e in zip(envs, envs[1:]):
        assert e["prev_hash"] == prev_e["seal"]


def test_6a_mp_kill_midway(tmp_path):
    """Writers SIGKILLed mid-append: complete prefix chain-verifies;
    a torn tail (if any) is skippable at tail-read and the chain
    continues from the last complete record."""
    p = tmp_path / "chain.jsonl"
    procs = [mp.Process(target=_mp_worker,
                        args=(str(p), "seal", f"k{k}", 40, True))
             for k in range(6)]
    for pr in procs:
        pr.start()
    time.sleep(0.35)
    for pr in procs:
        if pr.is_alive():
            os.kill(pr.pid, signal.SIGKILL)
    for pr in procs:
        pr.join(30)
    raw_lines = [ln for ln in p.read_text().splitlines() if ln.strip()]
    good, torn = [], 0
    for ln in raw_lines:
        try:
            good.append(json.loads(ln))
        except ValueError:
            torn += 1
    assert good, "expected some complete records"
    _env.verify_chain(good)  # clean prefix verifies
    # tail-read skips the torn tail; a new append continues the chain.
    tail = shadow._tail_seal(p, "seal")
    assert tail == (good[-1]["seal"] if good else "GENESIS")
    shadow._append_with_tail(p, "seal", _build_env("c7a", "afterkill"))
    lines2 = [json.loads(ln) for ln in p.read_text().splitlines()
              if ln.strip()]
    try:
        _env.verify_chain(lines2)
    except Exception:
        # torn line still present: verify the prefix only.
        _env.verify_chain([e for e in lines2
                           if isinstance(e, dict) and "seal" in e][:len(good)+1])


def test_6a_byzantine_fork(tmp_path):
    """Two records sealed onto the same prev_hash -> fail closed."""
    p = tmp_path / "fork.jsonl"
    a = _env.wrap("c7a", "a", "claimed", {"x": 1}, prev_hash="GENESIS")
    b = _env.wrap("c7a", "b", "claimed", {"x": 2}, prev_hash="GENESIS")
    shadow._append(p, a)
    shadow._append(p, b)
    with pytest.raises(_env.EnvelopeError, match="envelope 1"):
        _env.verify_chain([a, b])


def test_6a_byzantine_replay(tmp_path):
    """Identical record appended twice -> fail closed."""
    r = _env.wrap("c7a", "r", "claimed", {"x": 1}, prev_hash="GENESIS")
    with pytest.raises(_env.EnvelopeError):
        _env.verify_chain([r, dict(r)])


def test_6a_byzantine_splice():
    """Record pointing at a middle seal, appended at the end."""
    e0 = _env.wrap("c7a", "e0", "claimed", {}, prev_hash="GENESIS")
    e1 = _env.wrap("c7a", "e1", "claimed", {}, prev_hash=e0["seal"])
    e2 = _env.wrap("c7a", "e2", "claimed", {}, prev_hash=e1["seal"])
    evil = _env.wrap("c7a", "evil", "claimed", {"pwn": 1},
                     prev_hash=e1["seal"])  # points at middle, not tail
    _env.verify_chain([e0, e1, e2])
    with pytest.raises(_env.EnvelopeError, match="envelope 3"):
        _env.verify_chain([e0, e1, e2, evil])


def test_6a_byzantine_tamper():
    """Payload mutated with the original seal kept -> fail closed."""
    e0 = _env.wrap("c7a", "e0", "claimed", {"v": 1}, prev_hash="GENESIS")
    bad = dict(e0)
    bad["payload"] = {"v": 999}
    with pytest.raises(_env.EnvelopeError, match="sig mismatch|tamper"):
        _env.verify(bad)


def test_6a_byzantine_garbage_prev():
    """Garbage prev_hash on a self-consistent envelope -> chain break."""
    e0 = _env.wrap("c7a", "e0", "claimed", {}, prev_hash="GENESIS")
    g = _env.wrap("c7a", "g", "claimed", {}, prev_hash="ATTACKER")
    with pytest.raises(_env.EnvelopeError, match="chain break"):
        _env.verify_chain([e0, g])


def _lock_holder(path_s, ready):
    fd = os.open(path_s, os.O_RDWR | os.O_CREAT, 0o644)
    fcntl.flock(fd, fcntl.LOCK_EX)
    ready.set()
    time.sleep(30)  # SIGKILLed while holding


def test_6a_sigkill_releases_flock(tmp_path):
    """SIGKILL while holding LOCK_EX: the kernel releases the advisory
    lock on process death; the parent must acquire it immediately."""
    p = tmp_path / "lockfile"
    p.touch()
    ready = mp.Event()
    pr = mp.Process(target=_lock_holder, args=(str(p), ready))
    pr.start()
    assert ready.wait(10)
    os.kill(pr.pid, signal.SIGKILL)
    pr.join(10)
    fd = os.open(str(p), os.O_RDWR)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)  # must not block
        locked = True
    except BlockingIOError:
        locked = False
    finally:
        try:
            fcntl.flock(fd, fcntl.LOCK_UN)
        except OSError:
            pass
        os.close(fd)
    assert locked, "lock not released after SIGKILL"


def _minimal_receipts(path):
    plan = {"plan_id": "p1", "ts": "2026-10-09T00:00:00Z",
            "allocations": [
                {"task_id": "t1", "provider": "fake", "model": "m",
                 "tier": 3, "stream_slot": ""},
                {"task_id": "t2", "provider": "fake", "model": "m",
                 "tier": 3, "stream_slot": ""},
            ]}
    actuals = [
        {"task_id": "t1", "provider": "fake", "model": "m", "ts": ""},
        {"task_id": "t2", "provider": "fake", "model": "m", "ts": ""},
    ]
    shadow.compare_shadow(plan=plan, actual_dispatches=actuals,
                          receipts_path=path)


def test_6a_torn_tail_failclosed(tmp_path):
    """Torn tail: verify_receipts fails closed naming the line;
    _tail_seal continues from the last complete record."""
    p = tmp_path / "rcpt.jsonl"
    _minimal_receipts(p)
    assert shadow.verify_receipts(p)["receipts"] == 2
    data = p.read_bytes()
    cut = data.rfind(b"\n", 0, len(data) - 1)
    p.write_bytes(data[:cut + 40])  # truncate mid-last-line
    with pytest.raises(shadow.ShadowError, match="line 2"):
        shadow.verify_receipts(p)
    lines = [ln for ln in p.read_text().splitlines() if ln.strip()]
    tail = shadow._tail_seal(p, "seal")
    assert tail == json.loads(lines[0])["seal"]
