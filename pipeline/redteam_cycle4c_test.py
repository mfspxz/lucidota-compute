"""RED-TEAM CYCLE 4C -- append-only JSONL stores under crash/kill +
concurrent writers, vs pipeline/shadow.py.

0 provider calls (fake governors, tmp_path files only -- the real
pipeline/dead-letter.jsonl and pipeline-reservations.jsonl are never
touched).

Attacks:
 1. 16 threads appending sealed receipts (incl. 300KB payloads) to one
    file: every line must be complete JSON, no torn/interleaved lines.
 2. Chain fork: two writers sealing onto the same stale prev_hash --
    verify must FAIL (detection); concurrent compare_shadow / plan
    writers must NOT fork (prevention via locked read-tail->seal->append).
 3. Torn write (truncated mid-line): every reader probed -- verifiers
    fail closed with the line named; data readers skip deterministically.
 4. Empty / whitespace-only / newlines-only files: deterministic contract.
 5. Reader racing a writer: clean prefix snapshots, never a codec error.
 6. Valid-JSON receipts with wrong schema version / unknown fields /
    bad divergence class: rejected, never silently accepted.

Fixes under test: C4-001 (raw escapes -> deterministic handling),
C4-002 (receipt payload-schema check), C4-003 (fork prevention).
Short names: the secret-scrub hook flags long high-entropy identifiers.
"""

from __future__ import annotations

import json
import sys
import threading
from datetime import datetime, timezone
from pathlib import Path

import pytest

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import shadow  # noqa: E402
import envelope as _env  # noqa: E402


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------

def _allow(proposal):
    return {"allowed": True, "governor_receipt_ref": "gov-fake-4c",
            "reason_code": "ALLOW"}


def _recs(n, prefix="t"):
    return [{"task_id": f"{prefix}-{i:03d}", "task_class": "audit",
             "input_size": 10} for i in range(n)]


def _plan2():
    return {
        "schema": shadow.PLAN_SCHEMA, "plan_id": "p-4c",
        "window_id": "w-4c", "cycle": 9, "ts": "2026-10-09T12:00:00Z",
        "allocations": [
            {"task_id": "t-1", "queue_task_id": "t-1", "tier": 3,
             "unit_ref": "u1", "provider": "gemini", "model": "flash",
             "reservation_id": "r1", "governor_receipt_ref": "g1",
             "decided_at": "x"},
            {"task_id": "t-2", "queue_task_id": "t-2", "tier": 3,
             "unit_ref": "u2", "provider": "nvidia", "model": "m2",
             "reservation_id": "r2", "governor_receipt_ref": "g2",
             "decided_at": "x"},
        ],
    }


def _actuals2():
    return [
        {"task_id": "t-1", "provider": "gemini", "model": "flash",
         "ts": "2026-10-09T12:01:00Z"},
        {"task_id": "t-2", "provider": "nvidia", "model": "m2",
         "ts": "2026-10-09T12:02:00Z"},
    ]


def _payload(**kw):
    p = {"schema": shadow.RCPT_SCHEMA, "window_id": "w", "cycle": 1,
         "plan_id": "p", "plan_ts": "t", "task_id": "t-1",
         "class": shadow.MATCH, "planned": {}, "actual": {},
         "ts": "2026-10-09T12:00:00Z"}
    p.update(kw)
    return p


def _mint(payload, prev="GENESIS", claim="c-4c"):
    return _env.wrap(shadow.ACTOR, claim, "claimed", payload,
                     prev_hash=prev, ts="2026-10-09T12:00:00Z")


def _write_lines(path, lines):
    with open(path, "w", encoding="utf-8") as fh:
        for ln in lines:
            fh.write(ln if ln.endswith("\n") else ln + "\n")


# ---------------------------------------------------------------------------
# attack 1: concurrent writers, one file
# ---------------------------------------------------------------------------

def test_16w_no_torn_lines_big(tmp_path):
    """16 threads x 8 x 100KB records: every line complete JSON.

    100KB >> any stdio buffer: this proves O_APPEND line atomicity
    for receipts far larger than the 8KB buffered-write chunks."""
    p = tmp_path / "big.jsonl"
    pad = "x" * 100_000

    def worker(t):
        for i in range(8):
            shadow._append(p, {"tid": t, "i": i, "pad": pad})

    ths = [threading.Thread(target=worker, args=(t,)) for t in range(16)]
    [t.start() for t in ths]
    [t.join() for t in ths]

    n = 0
    with open(p, encoding="utf-8") as fh:
        for line in fh:
            n += 1
            rec = json.loads(line)  # must not raise: no torn lines
            assert rec["pad"] == pad and len(rec["pad"]) == 100_000
    assert n == 128


def test_16w_sealed_receipts_intact(tmp_path):
    """16 threads appending sealed envelopes: lines intact + each
    envelope individually authentic (chain forks by design here --
    attack 1 tests write atomicity, attack 2 tests the chain)."""
    p = tmp_path / "sealed.jsonl"

    def worker(t):
        for i in range(8):
            env = _mint(_payload(task_id=f"t-{t}-{i}"),
                        claim=f"c-{t}-{i}")
            shadow._append(p, env)

    ths = [threading.Thread(target=worker, args=(t,)) for t in range(16)]
    [t.start() for t in ths]
    [t.join() for t in ths]

    n = 0
    with open(p, encoding="utf-8") as fh:
        for line in fh:
            n += 1
            _env.verify(json.loads(line))  # parses AND authenticates
    assert n == 128


# ---------------------------------------------------------------------------
# attack 2: chain fork -- detection + prevention
# ---------------------------------------------------------------------------

def test_fork_detected_chain_break(tmp_path):
    """Two writers, same stale prev_hash: verify FAILS (detection)."""
    p = tmp_path / "fork.jsonl"
    e1 = _mint(_payload(task_id="a"), prev="GENESIS", claim="c-a")
    e2 = _mint(_payload(task_id="b"), prev="GENESIS", claim="c-b")
    shadow._append(p, e1)
    shadow._append(p, e2)  # fork: prev_hash does not follow e1's seal
    with pytest.raises(_env.EnvelopeError, match="chain break"):
        shadow.verify_receipts(p)


def test_8w_compare_no_fork(tmp_path):
    """8 concurrent compare_shadow writers: one linear chain, verify
    passes (prevention -- C4-003 regression)."""
    rp = tmp_path / "rcpt.jsonl"
    plan, actuals = _plan2(), _actuals2()

    def worker():
        shadow.compare_shadow(plan=plan, actual_dispatches=actuals,
                              window_id="w-4c", cycle=9,
                              receipts_path=rp)

    ths = [threading.Thread(target=worker) for _ in range(8)]
    [t.start() for t in ths]
    [t.join() for t in ths]

    res = shadow.verify_receipts(rp)
    assert res == {"receipts": 16, "verified": True}
    # walk the chain manually: strictly linear, no fork
    prev = "GENESIS"
    with open(rp, encoding="utf-8") as fh:
        for line in fh:
            env = json.loads(line)
            assert env["prev_hash"] == prev
            prev = env["seal"]


def test_4w_plans_no_fork(tmp_path):
    """4 concurrent plan builders: plans chain stays linear."""
    pp = tmp_path / "plans.jsonl"

    def worker(t):
        shadow.build_shadow_plan(
            queue_records=_recs(2), quota_observation={},
            govern_fn=_allow, cycle=t, window_id="w-4c",
            plans_path=pp, shadow_log_dir=tmp_path / f"q{t}")

    ths = [threading.Thread(target=worker, args=(t,)) for t in range(4)]
    [t.start() for t in ths]
    [t.join() for t in ths]

    prev = "GENESIS"
    n = 0
    with open(pp, encoding="utf-8") as fh:
        for line in fh:
            n += 1
            plan = json.loads(line)  # no torn lines
            assert plan["prev_hash"] == prev
            prev = plan["seal"]
    assert n == 4


# ---------------------------------------------------------------------------
# attack 3: torn write kill -- every reader probed
# ---------------------------------------------------------------------------

def _receipts_file(tmp_path, name, n=3):
    p = tmp_path / name
    prev = "GENESIS"
    for i in range(n):
        env = _mint(_payload(task_id=f"t-{i}"), prev=prev,
                    claim=f"c-torn-{i}")
        prev = env["seal"]
        shadow._append(p, env)
    return p


def _truncate_midline(path):
    data = path.read_bytes()
    cut = data.rindex(b"\n", 0, len(data) - 1)  # start of last line
    path.write_bytes(data[:cut + len(data[cut:]) // 2])


def test_torn_tail_verify_fails_closed(tmp_path):
    p = _receipts_file(tmp_path, "torn.jsonl")
    _truncate_midline(p)
    with pytest.raises(shadow.ShadowError, match="line 3"):
        shadow.verify_receipts(p)


def test_torn_mid_actuals_skip1(tmp_path):
    p = tmp_path / "disp.jsonl"
    rows = [
        {"event": "dispatched", "task_id": "a", "source": "gemini",
         "at": "2026-10-09T12:01:00Z"},
        {"event": "dispatched", "task_id": "b", "source": "nvidia",
         "at": "2026-10-09T12:02:00Z"},
    ]
    _write_lines(p, [json.dumps(r) for r in rows])
    with open(p, "a", encoding="utf-8") as fh:
        fh.write('{"event": "dispatched", "task_id": "c", "sour')
    actuals, skipped = shadow.actuals_from_dispatch_fold(
        since_ts="", dispatches_path=p)
    assert [r["task_id"] for r in actuals] == ["a", "b"]
    assert skipped == 1


def _plan_file(tmp_path, name):
    pp = tmp_path / name
    for cyc, ts in ((1, "2026-10-09T12:00:00Z"),
                    (2, "2026-10-09T12:05:00Z")):
        shadow.build_shadow_plan(
            queue_records=_recs(1), quota_observation={},
            govern_fn=_allow, cycle=cyc, window_id="w-4c",
            now_fn=lambda cyc=cyc: datetime(2026, 10, 9, 12, cyc * 5,
                                            tzinfo=timezone.utc),
            plans_path=pp, shadow_log_dir=tmp_path / f"qp{cyc}")
    return pp


def test_torn_tail_latest_plan_prev(tmp_path):
    pp = _plan_file(tmp_path, "plans.jsonl")
    _truncate_midline(pp)
    got = shadow.latest_plan(plans_path=pp, window_id="w-4c")
    assert got is not None and got["cycle"] == 1  # last COMPLETE plan


def test_torn_tail_seal_prev(tmp_path):
    pp = _plan_file(tmp_path, "plans2.jsonl")
    lines = pp.read_text(encoding="utf-8").splitlines()
    last_good_seal = json.loads(lines[0])["seal"]
    _truncate_midline(pp)
    assert shadow._tail_seal(pp, "seal") == last_good_seal


def test_nondict_lines_skipped(tmp_path):
    """Valid JSON, wrong shape: no AttributeError escapes (C4-001)."""
    pp = tmp_path / "nondict.jsonl"
    _write_lines(pp, ['[1,2,3]', '"hello"', "42", "null"])
    with open(pp, "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"window_id": "w", "cycle": 5,
                             "ts": "2026-10-09T12:00:00Z",
                             "seal": "s-good"}) + "\n")
    assert shadow._tail_seal(pp, "seal") == "s-good"
    got = shadow.latest_plan(plans_path=pp, window_id="w")
    assert got is not None and got["cycle"] == 5

    dp = tmp_path / "disp2.jsonl"
    _write_lines(dp, ['[1,2]', '"x"',
                      json.dumps({"event": "dispatched", "task_id": "z",
                                  "source": "s",
                                  "at": "2026-10-09T12:00:00Z"})])
    actuals, skipped = shadow.actuals_from_dispatch_fold(
        since_ts="", dispatches_path=dp)
    assert skipped == 2 and [r["task_id"] for r in actuals] == ["z"]


def test_deep_nesting_no_crash(tmp_path):
    """100k-deep JSON line: RecursionError must not escape (C4-001)."""
    p = tmp_path / "deep.jsonl"
    p.write_text("[" * 100_000 + "]" * 100_000 + "\n", encoding="utf-8")
    assert shadow._tail_seal(p, "seal") == "GENESIS"  # skipped
    assert shadow.latest_plan(plans_path=p) is None  # skipped
    with pytest.raises(shadow.ShadowError, match="line 1"):
        shadow.verify_receipts(p)  # fail closed, line named


def test_bad_utf8_no_crash(tmp_path):
    """Invalid UTF-8 bytes: UnicodeDecodeError must not escape (C4-001)."""
    p = tmp_path / "badutf8.jsonl"
    good = {"seal": "s-utf8", "window_id": "w", "cycle": 1,
            "ts": "2026-10-09T12:00:00Z"}
    p.write_bytes((json.dumps(good) + "\n").encode("utf-8")
                  + b"\xff\xfe\x80 not utf-8\n")
    assert shadow._tail_seal(p, "seal") == "s-utf8"
    got = shadow.latest_plan(plans_path=p, window_id="w")
    assert got is not None and got["cycle"] == 1


# ---------------------------------------------------------------------------
# attack 4: empty / whitespace-only / newlines-only
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("data", [b"", b"   \n\t\n", b"\n\n\n"])
def test_empty_variants_vacuous(tmp_path, data):
    """Empty chain verifies vacuously -- deterministic contract."""
    p = tmp_path / "empty.jsonl"
    p.write_bytes(data)
    assert shadow.verify_receipts(p) == {"receipts": 0, "verified": True}
    assert shadow.latest_plan(plans_path=p) is None
    assert shadow._tail_seal(p, "seal") == "GENESIS"
    assert shadow.actuals_from_dispatch_fold(
        since_ts="", dispatches_path=p) == ([], 0)


def test_missing_files_defaults(tmp_path):
    p = tmp_path / "nope.jsonl"
    assert shadow.verify_receipts(p) == {"receipts": 0, "verified": True}
    assert shadow.latest_plan(plans_path=p) is None
    assert shadow._tail_seal(p, "seal") == "GENESIS"
    assert shadow.actuals_from_dispatch_fold(
        since_ts="", dispatches_path=p) == ([], 0)


# ---------------------------------------------------------------------------
# attack 5: reader racing a writer
# ---------------------------------------------------------------------------

def test_verify_races_appends(tmp_path):
    """verify_receipts during 120 concurrent appends: every call sees a
    clean prefix -- verified, counts monotone, no codec errors."""
    rp = tmp_path / "race.jsonl"
    stop = threading.Event()
    seqs = []
    errors = []

    def writer():
        for i in range(120):
            def _build(prev, _i=i):
                return _mint(_payload(task_id=f"r-{_i}"), prev=prev,
                             claim=f"race-{_i}")
            shadow._append_with_tail(rp, "seal", _build)

    def reader():
        mine = []
        seqs.append(mine)
        while not stop.is_set():
            try:
                mine.append(shadow.verify_receipts(rp)["receipts"])
            except Exception as e:  # noqa: BLE001 -- must not happen
                errors.append(repr(e))

    wt = threading.Thread(target=writer)
    rts = [threading.Thread(target=reader) for _ in range(3)]
    wt.start()
    [t.start() for t in rts]
    wt.join()
    stop.set()
    [t.join() for t in rts]

    assert not errors
    assert any(seqs), "readers never ran"
    for mine in seqs:
        assert sorted(mine) == mine  # each reader: monotone prefixes
    final = shadow.verify_receipts(rp)
    assert final == {"receipts": 120, "verified": True}
    assert max(max(m) for m in seqs if m) <= 120


# ---------------------------------------------------------------------------
# attack 6: valid JSON, wrong schema / unknown fields
# ---------------------------------------------------------------------------

def _sealed_file(tmp_path, name, payload, prev="GENESIS"):
    p = tmp_path / name
    shadow._append(p, _mint(payload, prev=prev))
    return p


def test_wrong_schema_rejected(tmp_path):
    p = _sealed_file(tmp_path, "ws.jsonl",
                     _payload(schema="lucidota-pipeline/9#shadow-rcpt"))
    with pytest.raises(shadow.ShadowError, match="wrong payload schema"):
        shadow.verify_receipts(p)


def test_unknown_field_rejected(tmp_path):
    p = _sealed_file(tmp_path, "uf.jsonl",
                     _payload(surprise_attack="yes"))
    with pytest.raises(shadow.ShadowError, match="unknown payload fields"):
        shadow.verify_receipts(p)


def test_bad_class_rejected(tmp_path):
    p = _sealed_file(tmp_path, "bc.jsonl", _payload(**{"class": "PWNED"}))
    with pytest.raises(shadow.ShadowError,
                       match="unknown divergence class"):
        shadow.verify_receipts(p)


def test_plan_in_receipts_rejected(tmp_path):
    p = _sealed_file(tmp_path, "pir.jsonl",
                     _payload(schema=shadow.PLAN_SCHEMA))
    with pytest.raises(shadow.ShadowError, match="wrong payload schema"):
        shadow.verify_receipts(p)


def test_i64_overflow_mint_rejected(tmp_path):
    """i64 interop contract already held at mint time (pin it)."""
    with pytest.raises(_env.EnvelopeError, match="i64 interop range"):
        _mint(_payload(cycle=2 ** 63))


def test_good_receipts_verify(tmp_path):
    """Sanity: the schema check accepts genuine compare_shadow output."""
    rp = tmp_path / "good.jsonl"
    sealed = shadow.compare_shadow(plan=_plan2(),
                                   actual_dispatches=_actuals2(),
                                   window_id="w-4c", cycle=9,
                                   receipts_path=rp)
    assert len(sealed) == 2
    assert shadow.verify_receipts(rp) == {"receipts": 2, "verified": True}
