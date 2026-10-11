"""PIPE-010 -- shadow wiring tests. 0 provider calls.

Covers: plan builder (chained append, bounded units, crash evidence),
divergence comparator (all five classes), envelope-sealed receipts with
verify_chain, and the actual-dispatch readers. Short names: the
secret-scrub pre-commit hook flags long high-entropy identifiers.
"""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import pytest

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import shadow  # noqa: E402
import envelope as _env  # noqa: E402


def _recs(n, prefix="t"):
    return [{"task_id": f"{prefix}-{i:03d}",
             "task_class": "audit", "input_size": 10}
            for i in range(n)]


def _allow(proposal):
    return {"allowed": True, "governor_receipt_ref": "gov-fake-1",
            "reason_code": "ALLOW"}


def _now():
    return datetime(2026, 10, 9, 12, 0, 0, tzinfo=timezone.utc)


def _plan(tmp_path, n=3, **kw):
    kw.setdefault("queue_records", _recs(n))
    kw.setdefault("quota_observation", {"nvidia_paused": True})
    kw.setdefault("govern_fn", _allow)
    kw.setdefault("cycle", 7)
    kw.setdefault("window_id", "w-t")
    kw.setdefault("now_fn", _now)
    kw.setdefault("plans_path", tmp_path / "plans.jsonl")
    kw.setdefault("shadow_log_dir", tmp_path / "shq")
    return shadow.build_shadow_plan(**kw)


def test_plan_builds_and_chains(tmp_path):
    # MIXED: plans chain (PROPERTY); exact plan field pins (CHANGE-DETECTION)
    p1 = _plan(tmp_path)
    assert p1["schema"] == shadow.PLAN_SCHEMA
    assert p1["mode"] == "shadow" and p1["cycle"] == 7
    assert len(p1["allocations"]) == 3
    assert p1["allocator_crashes"] == 0
    assert p1["quota_observation"] == {"nvidia_paused": True}
    a0 = p1["allocations"][0]
    assert a0["queue_task_id"] == "t-000"
    assert a0["provider"] == "nvidia"
    assert a0["governor_receipt_ref"] == "gov-fake-1"
    p2 = _plan(tmp_path, cycle=8)
    assert p2["prev_hash"] == p1["seal"]
    lines = (tmp_path / "plans.jsonl").read_text().strip().split("\n")
    assert len(lines) == 2


def test_plan_bounded(tmp_path):
    # MIXED: bounded allocation (PROPERTY); MAX_PLAN_UNITS cap pin (CHANGE-DETECTION)
    p = _plan(tmp_path, n=100)
    assert len(p["allocations"]) == shadow.MAX_PLAN_UNITS
    qo = p["queue_observed"]
    assert qo["queued_total"] == 100
    assert qo["planned_units"] == shadow.MAX_PLAN_UNITS
    assert qo["unique_task_ids"] == shadow.MAX_PLAN_UNITS


def test_plan_empty_queue(tmp_path):
    # CHANGE-DETECTION: pins empty-queue behavior; update freely on behavior change; never cite as proof
    p = _plan(tmp_path, n=0)
    assert p["allocations"] == [] and p["allocator_crashes"] == 0
    assert p["queue_observed"]["queued_total"] == 0


def test_plan_crash_recorded(tmp_path):
    p = _plan(tmp_path, queue_records=["boom"])
    assert p["allocator_crashes"] == 1
    assert "AttributeError" in p["crash_detail"]
    assert p["allocations"] == []
    # crash is evidence, not silence: the plan still lands, chained
    assert (tmp_path / "plans.jsonl").is_file()


def test_plan_deny_refusals(tmp_path):
    def _deny(proposal):
        return {"allowed": False, "reason_code": "UNAVAILABLE",
                "governor_receipt_ref": ""}

    p = _plan(tmp_path, govern_fn=_deny)
    assert p["allocations"] == []
    assert len(p["refusals"]) == 3
    assert p["allocator_crashes"] == 0


def _actuals_for(plan, order, provider_over=None, extra=()):
    prov = provider_over or {}
    out = []
    amap = {a["queue_task_id"]: a for a in plan["allocations"]}
    for i, tid in enumerate(order):
        a = amap[tid]
        pr, mo = prov.get(tid, (a["provider"], a["model"]))
        out.append({"task_id": tid, "provider": pr, "model": mo,
                    "ts": f"2026-10-09T12:0{i}:00Z"})
    for tid in extra:
        out.append({"task_id": tid, "provider": "gemini",
                    "model": "gemini-direct",
                    "ts": "2026-10-09T12:09:00Z"})
    return out


def test_compare_all_match(tmp_path):
    plan = _plan(tmp_path)
    order = [a["queue_task_id"] for a in plan["allocations"]]
    rcpts = shadow.compare_shadow(
        plan=plan, actual_dispatches=_actuals_for(plan, order),
        receipts_path=tmp_path / "rcpt.jsonl", now_fn=_now)
    assert [r["payload"]["class"] for r in rcpts] == ["MATCH"] * 3
    assert shadow.verify_receipts(tmp_path / "rcpt.jsonl") == \
        {"receipts": 3, "verified": True}


def test_compare_divergences(tmp_path):
    plan = _plan(tmp_path, n=4)
    # t-000 MATCH; t-001+t-002 swapped -> ORDER_DIFF both;
    # t-003 other provider -> PROVIDER_DIFF; t-009 extra -> UNPLANNED
    actuals = _actuals_for(
        plan, ["t-000", "t-002", "t-001"],
        provider_over={"t-002": ("gemini", "gemini-direct")},
        extra=("t-009",))
    rcpts = shadow.compare_shadow(
        plan=plan, actual_dispatches=actuals,
        receipts_path=tmp_path / "rcpt.jsonl", now_fn=_now)
    got = {r["payload"]["task_id"]: r["payload"]["class"] for r in rcpts}
    assert got == {"t-000": "MATCH", "t-001": "ORDER_DIFF",
                   "t-002": "PROVIDER_DIFF", "t-003": "PLAN_UNEXECUTED",
                   "t-009": "UNPLANNED_DISPATCH"}
    # sealed + chained: independent verify_chain passes
    envs = [json.loads(l) for l in
            (tmp_path / "rcpt.jsonl").read_text().strip().split("\n")]
    _env.verify_chain(envs)
    assert shadow.verify_receipts(tmp_path / "rcpt.jsonl")["receipts"] == 5


def test_receipts_chain_across_cycles(tmp_path):
    p1 = _plan(tmp_path, cycle=1)
    p2 = _plan(tmp_path, cycle=2)
    rp = tmp_path / "rcpt.jsonl"
    shadow.compare_shadow(plan=p1, actual_dispatches=[],
                          receipts_path=rp, now_fn=_now)
    shadow.compare_shadow(plan=p2, actual_dispatches=[],
                          receipts_path=rp, now_fn=_now)
    envs = [json.loads(l) for l in rp.read_text().strip().split("\n")]
    assert len(envs) == 6  # 3 planned each, all PLAN_UNEXECUTED
    assert all(e["payload"]["class"] == "PLAN_UNEXECUTED" for e in envs)
    _env.verify_chain(envs)


def test_actuals_readers(tmp_path):
    # CHANGE-DETECTION: pins reader parsing details; update freely on behavior change; never cite as proof
    fold = tmp_path / "d.jsonl"
    fold.write_text(
        '{"event":"dispatched","task_id":"t-001","source":"nvidia",'
        '"at":"2026-10-09T12:01:00Z"}\n'
        '{"event":"completed","task_id":"t-001","source":"nvidia",'
        '"at":"2026-10-09T12:02:00Z"}\n'
        "not json\n"
        '{"event":"dispatched","task_id":"t-002","source":"gemini",'
        '"at":"2026-10-09T11:59:00Z"}\n', encoding="utf-8")
    rows, skipped = shadow.actuals_from_dispatch_fold(
        since_ts="2026-10-09T12:00:00Z", dispatches_path=fold)
    assert skipped == 1
    assert [(r["task_id"], r["provider"]) for r in rows] == [("t-001",
                                                             "nvidia")]
    ex = tmp_path / "e.jsonl"
    ex.write_text('{"id":"ex-1","source":"nvidia","model":"m",'
                  '"ts":"2026-10-09T12:03:00Z"}\n', encoding="utf-8")
    rows, _ = shadow.actuals_from_executions(
        since_ts="2026-10-09T12:00:00Z", executions_path=ex)
    assert rows[0]["task_id"] == "ex-1"


def test_actuals_missing_file(tmp_path):
    rows, skipped = shadow.actuals_from_dispatch_fold(
        since_ts="2026-10-09T12:00:00Z",
        dispatches_path=tmp_path / "nope.jsonl")
    assert rows == [] and skipped == 0


def test_window_id_format():
    # CHANGE-DETECTION: pins window-id format; update freely on behavior change; never cite as proof
    wid = shadow.window_id(_now)
    assert wid == "w-20261009T120000Z"


def test_latest_plan(tmp_path):
    # CHANGE-DETECTION: pins latest-plan selection; update freely on behavior change; never cite as proof
    assert shadow.latest_plan(
        plans_path=tmp_path / "p.jsonl") is None
    _plan(tmp_path, cycle=1, window_id="w-a")
    _plan(tmp_path, cycle=2, window_id="w-a")
    _plan(tmp_path, cycle=3, window_id="w-b")
    pp = tmp_path / "plans.jsonl"
    assert shadow.latest_plan(
        plans_path=pp, window_id="w-a")["cycle"] == 2
    assert shadow.latest_plan(
        plans_path=pp, window_id="w-a",
        before_cycle=2)["cycle"] == 1
    assert shadow.latest_plan(
        plans_path=pp, window_id="w-z") is None


def test_actuals_from_queue(tmp_path):
    # MIXED: unknown provider/order never false-DIFFs (PROPERTY); exact class mapping pins (CHANGE-DETECTION)
    plan = _plan(tmp_path, n=3)
    cur = [{"task_id": "t-000", "status": "completed"},
           {"task_id": "t-001", "status": "queued"},
           {"task_id": "t-002", "status": "failed"},
           {"task_id": "t-007", "status": "completed"}]
    actuals = shadow.actuals_from_queue(plan, cur)
    assert [(a["task_id"], a["status"]) for a in actuals] == [
        ("t-000", "completed"), ("t-002", "failed")]
    assert all(a["evidence"] == "queue-transition" for a in actuals)
    rcpts = shadow.compare_shadow(
        plan=plan, actual_dispatches=actuals,
        receipts_path=tmp_path / "r.jsonl", now_fn=_now)
    got = {r["payload"]["task_id"]: r["payload"]["class"]
           for r in rcpts}
    # provider/order unknown -> MATCH on dispatch, never a false DIFF
    assert got == {"t-000": "MATCH", "t-001": "PLAN_UNEXECUTED",
                   "t-002": "MATCH"}


def test_queued_ids_recorded(tmp_path):
    # CHANGE-DETECTION: pins queued_ids field; update freely on behavior change; never cite as proof
    p = _plan(tmp_path, n=5)
    assert p["queued_ids"] == [f"t-{i:03d}" for i in range(5)]
    assert p["queued_ids_capped"] is False


def test_govern_sees_queue_record(tmp_path):
    seen = []

    def _gov(p):
        seen.append(p)
        return {"allowed": True, "governor_receipt_ref": "g1",
                "reason_code": "ALLOW"}

    _plan(tmp_path, n=2, govern_fn=_gov)
    assert [p["queue_record"]["task_id"] for p in seen] == ["t-000",
                                                           "t-001"]


def test_plan_unique_task_ids(tmp_path):
    recs = ([{"task_id": "t-dup"}] * 3
            + [{"task_id": "t-001"}])
    p = _plan(tmp_path, queue_records=recs)
    assert p["queue_observed"]["unique_task_ids"] == 2
    rcpts = shadow.compare_shadow(
        plan=p, actual_dispatches=[],
        receipts_path=tmp_path / "r.jsonl", now_fn=_now)
    assert len(rcpts) == 2  # comparator keys on task identity


# ------------------------------------------------------------------
# PIPE-010 coverage fix: pacer-stream plan scope + restated predicate.
# ------------------------------------------------------------------

def _cand(i, lane="nvidia", rnd=1):
    spec = {"kind": "k", "objective": f"obj-{i:02d}"}
    return {"lane": lane, "corpus_index": i, "round": rnd, "spec": spec,
            "slot_id": shadow.slot_id_for(lane, rnd, spec),
            "queue_record": {"task_id": "", "objective": f"obj-{i:02d}",
                             "task_class": "audit", "input_size": 10,
                             "priority": "P3", "classification": "X",
                             "extra": {}}}


def test_slot_id_roundtrip():
    # MIXED: roundtrip/stability (PROPERTY); slot- prefix + len==21 format pin (CHANGE-DETECTION)
    spec = {"kind": "cross_review", "objective": "obj-a",
            "required_artifact": "audit report for x.rs"}
    s1 = shadow.slot_id_for("nvidia", 3, spec)
    assert s1.startswith("slot-") and len(s1) == 21
    rec = {"objective": "obj-a", "required_artifact": "audit report for x.rs",
           "extra": {"burn_lane": "nvidia", "burn_round": 3,
                     "burn_kind": "cross_review"}}
    assert shadow.slot_id_from_record(rec) == s1
    # stable across requeues: same spec content -> same slot
    assert shadow.slot_id_from_record(rec) == s1
    # missing provenance -> None, never guessed
    assert shadow.slot_id_from_record({"objective": "x"}) is None
    assert shadow.slot_id_from_record({}) is None
    assert shadow.slot_id_from_record(
        {"objective": "x", "extra": {"burn_lane": "nvidia"}}) is None
    # distinct slots differ (round, artifact both discriminate)
    s2 = shadow.slot_id_for("nvidia", 4, spec)
    assert s1 != s2
    s3 = shadow.slot_id_for("nvidia", 3,
                            {**spec, "required_artifact": "audit report "
                                                           "for y.rs"})
    assert s1 != s3


def test_plan_stream_scope(tmp_path):
    # CHANGE-DETECTION: pins stream scope shape; update freely on behavior change; never cite as proof
    cands = [_cand(i) for i in range(4)]
    p = _plan(tmp_path, n=2, pacer_candidates=cands)
    allocs = p["allocations"]
    assert len(allocs) == 6
    # backlog first, stream after (stable receipt order)
    assert [a["queue_task_id"] for a in allocs[:2]] == ["t-000", "t-001"]
    stream = allocs[2:]
    assert [a["stream_slot"] for a in stream] == \
        [c["slot_id"] for c in cands]
    assert all(a["queue_task_id"] == "" for a in stream)
    sc = p["stream_scope"]
    assert sc["per_lane"] == shadow.SHADOW_STREAM_PEEK
    assert sc["lanes"] == ["nvidia"]
    assert sc["slot_collisions"] == 0
    # backlog accounting unchanged by stream additions
    assert p["queue_observed"]["planned_units"] == 2


def test_stream_match_and_coverage(tmp_path):
    # synthetic pacer stream: 20 slots planned, 19 dispatch, 1 unknown.
    cands = [_cand(i) for i in range(20)]
    plan = _plan(tmp_path, n=0, pacer_candidates=cands)
    actuals = [{"task_id": f"new-{i:03d}", "slot_id": cands[i]["slot_id"],
                "provider": "", "model": "", "ts": "",
                "status": "completed", "evidence": "queue-new"}
               for i in range(19)]
    actuals.append({"task_id": "new-999", "slot_id": None,
                    "provider": "", "model": "", "ts": "",
                    "status": "completed", "evidence": "queue-new"})
    rp = tmp_path / "r.jsonl"
    shadow.compare_shadow(plan=plan, actual_dispatches=actuals,
                          receipts_path=rp, now_fn=_now)
    envs = [json.loads(l) for l in rp.read_text().strip().split("\n")]
    _env.verify_chain(envs)
    classified = [(e["payload"]["task_id"], e["payload"]["class"],
                   e["payload"]["planned"], e["payload"]["actual"])
                  for e in envs]
    rep = shadow.coverage_report(plans=[plan], classified=classified)
    assert rep["coverage"] == 1.0
    assert rep["planned_for"] == 19
    assert rep["dispatched_in_scope"] == 19
    assert rep["dispatched_out_of_scope"] == 1
    # the unplanned slot is PLAN_UNEXECUTED, not a coverage miss
    by_id = {c[0]: c[1] for c in classified}
    assert by_id[cands[19]["slot_id"]] == "PLAN_UNEXECUTED"


def test_actuals_new_tasks(tmp_path):
    plan = _plan(tmp_path, n=2)  # queued_ids: t-000, t-001
    cur = [
        {"task_id": "t-000", "status": "completed",
         "objective": "old", "extra": {}},
        {"task_id": "t-900", "status": "completed", "objective": "obj-z",
         "extra": {"burn_lane": "gemini", "burn_round": 4,
                   "burn_kind": "k2"}},
        {"task_id": "t-901", "status": "queued", "objective": "obj-q",
         "extra": {"burn_lane": "gemini", "burn_round": 4,
                   "burn_kind": "k2"}},
        {"task_id": "t-902", "status": "failed", "objective": "obj-nf"},
    ]
    actuals = shadow.actuals_new_tasks(plan, cur)
    by_id = {a["task_id"]: a for a in actuals}
    # t-000 in plan scope (backlog path handles it); t-901 not terminal
    assert set(by_id) == {"t-900", "t-902"}
    assert by_id["t-900"]["slot_id"] == shadow.slot_id_for(
        "gemini", 4, {"kind": "k2", "objective": "obj-z"})
    assert by_id["t-902"]["slot_id"] is None
    assert all(a["evidence"] == "queue-new" for a in actuals)


def test_known_ids_full_snapshot(tmp_path):
    # CHANGE-DETECTION: pins 256-cap legacy field; update freely on behavior change; never cite as proof
    p = _plan(tmp_path, n=300)
    assert p["queued_ids_capped"] is True
    assert len(p["queued_ids"]) == 256  # legacy capped field kept
    assert p["queued_ids_all"] == sorted(f"t-{i:03d}" for i in range(300))
    assert len(set(p["queued_ids_all"])) == 300


def test_new_tasks_ignore_old_history(tmp_path):
    # Trial-3 comparator defect: plan caps queued_ids at top-256 but the
    # queue holds ~2400 records with ~1300 historical terminal tasks.
    # Pre-trial tasks must NOT read as new dispatches.
    plan = _plan(tmp_path, n=300)
    cur = ([{"task_id": f"t-{i:03d}", "status": "completed",
             "created_at": "2026-10-08"} for i in range(260, 290)]
           + [{"task_id": f"t-{i:03d}", "status": "failed",
               "created_at": "2026-10-07"} for i in range(290, 300)]
           + [{"task_id": "t-brand-new", "status": "completed",
               "created_at": "2026-10-09T14:00:00Z"}])
    actuals = shadow.actuals_new_tasks(plan, cur)
    by_id = {a["task_id"]: a for a in actuals}
    # 40 pre-existing terminal tasks (beyond the 256 cap) excluded;
    # only the genuinely new task counts as a new dispatch.
    assert set(by_id) == {"t-brand-new"}
    assert by_id["t-brand-new"]["evidence"] == "queue-new"


def test_known_ids_fallback_old_plan(tmp_path):
    # CHANGE-DETECTION: pins backward-compat behavior; update freely on behavior change; never cite as proof
    plan = _plan(tmp_path, n=2)
    old = {"queued_ids": plan["queued_ids"]}  # no new fields
    assert shadow._plan_known_ids(old) == {"t-000", "t-001"}
    assert shadow._plan_known_ids(old, kind="pending") == {"t-000", "t-001"}
    assert shadow._plan_known_ids(plan) == {"t-000", "t-001"}
    assert shadow._plan_known_ids(plan, kind="pending") == {"t-000",
                                                             "t-001"}
    assert shadow._plan_known_ids({}) == set()


def test_snapshot_full_load_vs_pending(tmp_path):
    # Trial-4 measurement defect: the engine plans from Q.pending()
    # (status-filtered subset) but compares against Q._load() (all
    # records). A pending-only known set misclassifies pre-trial
    # terminal tasks as new dispatches (~2590 phantom
    # UNPLANNED_DISPATCH/window). The plan must carry the full
    # _load() snapshot for new-task detection and the pending set
    # for transition detection.
    pending = [{"task_id": f"p-{i:03d}", "status": "queued"}
               for i in range(10)]
    history = [{"task_id": f"h-{i:03d}", "status": "completed",
                "created_at": "2026-10-08"} for i in range(290)]
    plan = _plan(tmp_path, queue_records=pending,
                 snapshot_records=pending + history)
    assert len(plan["queued_ids_all"]) == 300
    assert plan["queued_pending_ids"] == sorted(f"p-{i:03d}"
                                               for i in range(10))
    # a pre-trial terminal task (in _load, not in pending) is NOT new
    cur = (pending + history
           + [{"task_id": "p-999", "status": "completed"}])
    by_id = {a["task_id"]: a
             for a in shadow.actuals_new_tasks(plan, cur)}
    assert set(by_id) == {"p-999"}
    # transition detection uses the pending set: a history task that
    # somehow changed status is not a "queued -> dispatched" event
    trans = shadow.actuals_from_queue(
        plan, [{"task_id": "p-001", "status": "completed"},
               {"task_id": "h-001", "status": "failed"}])
    assert [(a["task_id"], a["status"]) for a in trans] == [
        ("p-001", "completed")]


def test_coverage_vacuous_is_not_pass(tmp_path):
    rep = shadow.coverage_report(plans=[], classified=[])
    assert rep["coverage"] is None
    assert "not None" in rep["predicate"]


# ------------------------------------------------------------------
# Corpus.peek: pure, byte-identical to next(), zero side effects.
# ------------------------------------------------------------------

import threading  # noqa: E402
import burn  # noqa: E402


def _fake_corpus():
    c = burn.Corpus.__new__(burn.Corpus)
    c.base = {"nvidia": [
        {"kind": "a", "objective": f"o{i}", "prompt": f"p{i}",
         "task_class": "t", "priority": "P1", "classification": "C",
         "value": 0.5, "max_tokens": 10} for i in range(2)],
        "gemini": []}
    c.idx = {"nvidia": 0, "gemini": 0}
    c.round = {"nvidia": 0, "gemini": 0}
    c.lock = threading.Lock()
    return c


def test_corpus_peek_pure():
    # MIXED: peek purity, zero side effects (PROPERTY); exact index/round contract pin (CHANGE-DETECTION)
    c = _fake_corpus()
    peeked = c.peek("nvidia", 3)
    # 2-item base: the 2nd take wraps the index, so it stamps the NEW
    # round (this is next()'s original contract, preserved verbatim)
    assert [(ci, rnd) for ci, rnd, _ in peeked] == [(0, 0), (1, 1), (0, 1)]
    # state untouched by peek
    assert c.idx["nvidia"] == 0 and c.round["nvidia"] == 0
    # next() now returns byte-identical specs to the peek
    got = [c.next("nvidia") for _ in range(3)]
    for (_, _, pspec), gspec in zip(peeked, got):
        assert pspec == gspec
    # derivation matches next()'s contract: directive + round note
    assert got[0]["prompt"].startswith(burn.EFFICIENCY_DIRECTIVE)
    assert got[0]["round"] == 0 and got[2]["round"] == 1
    assert got[0]["input_size"] == max(64, len(got[0]["prompt"]) // 4)
    # peek with k=0 / negative -> []
    assert c.peek("nvidia", 0) == [] and c.peek("nvidia", -5) == []


def test_corpus_peek_empty_lane():
    c = _fake_corpus()
    with pytest.raises(RuntimeError):
        c.peek("gemini", 3)


def test_slot_fingerprint_invariant():
    # Design invariant check: on the actual engine corpus, every slot
    # collision is a prompt-excerpt-only duplicate -- no two specs that
    # differ in ANY queue-preserved field may share a slot. If a future
    # build_corpus change breaks this, the failure is loud, not a
    # silent mis-match in the comparator.
    groups = {}
    for lane, items in burn.CORPUS.base.items():
        for rnd in (0, 1, 2):
            for it in items:
                s = shadow.slot_id_for(lane, rnd, it)
                groups.setdefault(s, []).append((lane, rnd, it))
    n_collide = 0
    for s, members in groups.items():
        if len(members) < 2:
            continue
        n_collide += 1
        first = {k: v for k, v in members[0][2].items()
                 if k != "prompt"}
        for lane, rnd, it in members[1:]:
            rest = {k: v for k, v in it.items() if k != "prompt"}
            assert rest == first, (s, lane, rnd)
    # the invariant holds today AND the corpus is not degenerate:
    # some near-duplicates exist, and most slots are unique
    assert n_collide > 0
    assert n_collide < len(groups) // 4


# ------------------------------------------------------------------
# Startup guard init: fail-closed paused from persisted utilization.
# ------------------------------------------------------------------

def test_init_nvidia_pause_from_persisted(monkeypatch):
    old = dict(burn._nvidia_paused)
    try:
        monkeypatch.setattr(burn.B, "quota_state",
                            lambda: {"utilization": 0.9})
        burn._init_nvidia_pause()
        assert burn._nvidia_paused["paused"] is True
        assert "persisted" in burn._nvidia_paused["reason"]

        monkeypatch.setattr(burn.B, "quota_state",
                            lambda: {"utilization": 0.1})
        burn._init_nvidia_pause()
        assert burn._nvidia_paused["paused"] is False
        assert burn._nvidia_paused["reason"] == ""

        def _boom():
            raise OSError("no budget file")
        monkeypatch.setattr(burn.B, "quota_state", _boom)
        burn._init_nvidia_pause()
        assert burn._nvidia_paused["paused"] is True  # fail-closed

        monkeypatch.setattr(burn.B, "quota_state",
                            lambda: {"utilization": float("nan")})
        burn._init_nvidia_pause()
        assert burn._nvidia_paused["paused"] is True  # NaN fail-closed
    finally:
        burn._nvidia_paused.clear()
        burn._nvidia_paused.update(old)


def test_preflight_skips_nvidia_when_paused(monkeypatch):
    import sys
    import types
    old = dict(burn._nvidia_paused)
    calls = []
    nstub = types.ModuleType("nvidia")

    def _boom(*a, **k):
        calls.append((a, k))
        raise AssertionError("nvidia.execute must not fire while paused")
    nstub.execute = _boom
    monkeypatch.setitem(sys.modules, "nvidia", nstub)
    gstub = types.ModuleType("gemini")

    class _Ex:
        status = "ok"
    gstub.execute = lambda **k: _Ex()
    monkeypatch.setitem(sys.modules, "gemini", gstub)
    for name in ("gemini_rpm", "nvidia_rpm"):
        m = types.ModuleType(name)
        m.peek = lambda: {}
        monkeypatch.setitem(sys.modules, name, m)
    try:
        burn._nvidia_paused["paused"] = True
        burn.preflight()  # must not raise, must not touch nvidia
        assert calls == []
    finally:
        burn._nvidia_paused.clear()
        burn._nvidia_paused.update(old)
