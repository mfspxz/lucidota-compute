"""Red-team cycle 7C: falsification-chain integrity (integrity.py).

Read-only attacks: integrity.py is outside this lane's write scope
(~/workspace/compute/pipeline/ only), so confirmed defects here are
reported, not patched. Tests use tmp files only -- never the real
falsification.jsonl.

Attacks:
  FC-1  verify_chain racing a concurrent appender: a torn read must not
        produce a spurious corruption verdict.
  FC-2  truncation of the tail: chain verifies on the prefix (documented
        limit of unkeyed chains -- needs an external length anchor).
  FC-3  mid-file corrupt line: verify fails closed AND stays failed even
        though appends continue (fail-closed vs availability tension).
  FC-4  caller-supplied _seq/_prev_hash/_record_hash are ignored by
        append_chained (positive property: no byzantine field injection).
  FC-5  legacy-prefix tamper is detected via the genesis anchor.
  FC-6  full rewrite with recomputed hashes verifies (unkeyed-chain
        limit: tamper-evident, not tamper-proof).
"""

import json
import sys
import threading
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import integrity as integ  # noqa: E402


def _chain(p, n, tag="r"):
    for i in range(n):
        integ.append_chained(p, {"tag": tag, "i": i})
    return p


def test_7c_verify_under_concurrent_append(tmp_path):
    """verify_chain racing an appender must never report a spurious
    corruption: it may see a prefix, but never a torn line as failure.

    REGRESSION (C7C-001, fixed): verify_chain used to read without the
    sidecar inter-process lock while append_chained wrote under LOCK_EX;
    a verifier racing an appender could observe a torn tail and report
    spurious corruption on a file that verifies clean once appends stop.
    verify_chain now takes LOCK_SH on the sidecar (skipped when this
    process already holds the exclusive lock, e.g. recovery paths), so
    the spurious branch below must never fire.
    """
    p = tmp_path / "c.jsonl"
    _chain(p, 5)
    stop = threading.Event()
    spurious = []

    def _appender():
        i = 0
        while not stop.is_set():
            integ.append_chained(
                p, {"tag": "hot", "i": i, "pad": "y" * 50_000})
            i += 1

    def _verifier():
        while not stop.is_set():
            ok, lineno = integ.verify_chain(p)
            # A torn read shows up as (False, lineno) on a file whose
            # complete records all chain. Re-read to distinguish.
            if not ok:
                ok2, _ = integ.verify_chain(p)
                if ok2:
                    spurious.append(lineno)

    t1 = threading.Thread(target=_appender)
    t2 = threading.Thread(target=_verifier)
    t1.start()
    t2.start()
    t1.join(4)
    stop.set()
    t2.join(10)
    # The file itself is always intact (appends are locked); a spurious
    # verdict is a torn READ -- verify_chain takes no inter-process lock
    # while append_chained writes under the sidecar .lock. Confirm the
    # final file is fully valid, then document the race.
    ok, _ = integ.verify_chain(p)
    assert ok, "final file must be fully valid after appends stop"
    if spurious:
        pytest.fail(
            f"C7C-001 REGRESSION: verify_chain reported spurious corruption "
            f"at lines {spurious[:5]} on a file that verifies clean "
            f"once appends stop.")


def test_7c_truncation_silent(tmp_path):
    """Deleting the last record: the prefix still verifies. An unkeyed
    hash chain cannot detect truncation -- needs an external length
    anchor. Recorded as design (R17)."""
    p = tmp_path / "c.jsonl"
    _chain(p, 5)
    lines = [ln for ln in p.read_bytes().split(b"\n") if ln]
    p.write_bytes(b"\n".join(lines[:-1]) + b"\n")
    ok, lineno = integ.verify_chain(p)
    assert (ok, lineno) == (True, -1)


def test_7c_midfile_corrupt_bricks_verify(tmp_path):
    """A corrupt mid-file line fails verify closed -- and it stays
    failed even as new valid appends continue the chain. Fail-closed
    wins over availability; repair is manual. Recorded as design."""
    p = tmp_path / "c.jsonl"
    _chain(p, 3)
    with open(p, "ab") as f:
        f.write(b"{not json\n")
    _chain(p, 2, tag="after")
    ok, lineno = integ.verify_chain(p)
    assert ok is False and lineno == 4


def test_7c_caller_chain_fields_ignored(tmp_path):
    """Byzantine _seq/_prev_hash/_record_hash in the input record are
    overwritten by append_chained -- no field-injection fork."""
    p = tmp_path / "c.jsonl"
    _chain(p, 2)
    rec = integ.append_chained(p, {"x": 1, "_seq": 99,
                                   "_prev_hash": "EVIL",
                                   "_record_hash": "EVIL"})
    assert rec["_seq"] == 2
    assert rec["_prev_hash"] != "EVIL"
    assert rec["_record_hash"] != "EVIL"
    assert integ.verify_chain(p) == (True, -1)


def test_7c_legacy_prefix_tamper_detected(tmp_path):
    """Tampering a legacy (unchained) prefix record breaks the genesis
    anchor of the first chained record."""
    p = tmp_path / "c.jsonl"
    p.write_bytes(b'{"legacy": 1}\n{"legacy": 2}\n')
    _chain(p, 2)
    assert integ.verify_chain(p) == (True, -1)
    p.write_bytes(p.read_bytes().replace(b'"legacy": 1',
                                         b'"legacy": 999'))
    ok, lineno = integ.verify_chain(p)
    assert ok is False and lineno == 3


def test_7c_full_rewrite_verifies(tmp_path):
    """An attacker who rewrites every record with recomputed hashes
    produces a valid chain. Unkeyed chains are tamper-evident, not
    tamper-proof; the defense is append-only file control + external
    manifests. Recorded as design."""
    p = tmp_path / "c.jsonl"
    _chain(p, 3)
    lines = [json.loads(ln) for ln in p.read_text().splitlines()]
    for ln in lines:
        ln["payload"] = "forged"
        for k in ("_seq", "_prev_hash", "_record_hash"):
            ln.pop(k, None)
    p.write_bytes(b"")
    for ln in lines:
        integ.append_chained(p, ln)
    assert integ.verify_chain(p) == (True, -1)
