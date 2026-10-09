"""Red-team cycle 18.

C18-001: quota pool exhaustion races at exactly the limit boundary --
8 threads x reserve(1) on a limit-3 pool: exactly 3 reserve, 5 refuse
with BUDGET_EXCEEDED, held==3 (no overspend under the lock); exact-limit
reserve(units=3) is allowed, over-limit reserve(units=4) is refused
without partial spend.

C18-002: driver --live with hostile provider strings -- canonical_provider
fails closed (AllocatorError) on case variants, whitespace, path junk,
empty, None, unhashable and non-string inputs; a hostile adapter
provider_id aborts the run via _GuardAbort (no silent pool spend).

C18-003: tier-2 bundle merge with duplicate member ids -- HELD (no
defect): check_t2_consistency uses set semantics (duplicates are
redundant, not contradictory), and t2_envelope normalizes refs to a
sorted set at the envelope boundary, so the T2 worker never sees a
result twice. Pinned as deterministic contract.

C18-004: envelope receipt with 1MB+ claim fields -- a 2MB failure_reason
seals, verifies, and serializes without crash/hang; design note: no cap
on claim field size (bloat bounded only by max_attempts).

Zero provider calls: FakeAdapter only. Synthetic data only.
"""

import json
import sys
import threading
import time
from pathlib import Path

import pytest

_HERE = Path(__file__).resolve().parent
if str(_HERE) not in sys.path:
    sys.path.insert(0, str(_HERE))


def _pool(limit):
    return {"pool-e2e-test": {"limit": limit, "held": 0, "consumed": 0}}


def _coord(tmp_path, limit):
    from allocate import QuotaCoordinator
    return QuotaCoordinator(pools=_pool(limit),
                            log_path=tmp_path / "quota.jsonl")


# ---------------------------------------------------------------------------
# C18-001: pool exhaustion at the exact limit boundary
# ---------------------------------------------------------------------------

def test_c18a_race_at_limit(tmp_path):
    """8 threads race reserve(1) on a limit-3 pool: exactly 3 win, 5 are
    refused BUDGET_EXCEEDED, held==3 -- the check-then-act is atomic under
    the lock, no overspend."""
    coord = _coord(tmp_path, 3)
    results = []
    lock = threading.Lock()

    def worker(i):
        r = coord.reserve("pool-e2e-test",
                          {"task_id": f"t-{i}", "attempt_id": f"a-{i}",
                           "units": 1, "idempotency_key": f"k-{i}"},
                          kind="rpm")
        with lock:
            results.append(r)

    threads = [threading.Thread(target=worker, args=(i,)) for i in range(8)]
    for t in threads:
        t.start()
    for t in threads:
        t.join(30)
    assert not any(t.is_alive() for t in threads)
    assert len(results) == 8
    ok = [r for r in results if not r.get("refused")]
    refused = [r for r in results if r.get("refused")]
    assert len(ok) == 3, f"expected exactly 3 reservations, got {len(ok)}"
    assert len(refused) == 5
    assert all(r.get("reason_code") == "BUDGET_EXCEEDED" for r in refused)
    assert coord.pools["pool-e2e-test"]["held"] == 3
    assert len({r["reservation_id"] for r in ok}) == 3


def test_c18a_exact_limit_allowed(tmp_path):
    """reserve(units == limit) on an empty pool is allowed (boundary is
    inclusive: held+units > limit refuses); the next unit is refused."""
    coord = _coord(tmp_path, 3)
    r1 = coord.reserve("pool-e2e-test",
                       {"task_id": "t", "attempt_id": "a", "units": 3},
                       kind="rpm")
    assert not r1.get("refused")
    r2 = coord.reserve("pool-e2e-test",
                       {"task_id": "t2", "attempt_id": "a2", "units": 1},
                       kind="rpm")
    assert r2.get("refused") and r2.get("reason_code") == "BUDGET_EXCEEDED"
    assert coord.pools["pool-e2e-test"]["held"] == 3


def test_c18a_over_limit_no_partial(tmp_path):
    """reserve(units > limit) is refused outright -- no partial spend,
    held stays 0."""
    coord = _coord(tmp_path, 3)
    r = coord.reserve("pool-e2e-test",
                      {"task_id": "t", "attempt_id": "a", "units": 4},
                      kind="rpm")
    assert r.get("refused") and r.get("reason_code") == "BUDGET_EXCEEDED"
    assert coord.pools["pool-e2e-test"]["held"] == 0


# ---------------------------------------------------------------------------
# C18-002: hostile provider strings
# ---------------------------------------------------------------------------

def test_c18b_canonical_provider_hostile():
    """Every hostile provider shape fails closed with AllocatorError --
    never a raw KeyError/TypeError, never a silent default pool."""
    from allocate import canonical_provider, AllocatorError
    hostile = ["GEMINI-DIRECT", " gemini-direct", "gemini-direct ",
               "../etc", "gemini\x00direct", "", None, ["gemini"],
               {"p": "gemini"}, ("gemini",), 123, 4.5, True]
    for h in hostile:
        with pytest.raises(AllocatorError):
            canonical_provider(h)
    # The legitimate ids still canonicalize.
    assert canonical_provider("gemini-direct") == "gemini"
    assert canonical_provider("deepseek-flash") == "deepseek"


def test_c18b_cli_provider_rejected(tmp_path, monkeypatch, capsys):
    """--provider with path junk is a plain CLI error, exit 1, no
    dispatch attempted."""
    import driver
    from driver_dispatch import FakeAdapter, FakeDispatchClient
    monkeypatch.chdir(tmp_path)
    wo = tmp_path / "wo.txt"
    wo.write_text("Objective: X.\n\nDevelopment rules:\n- Preserve existing work.\n\n"
                  "Goal 1 [implement]: Do it.\nDone-When: done\n",
                  encoding="utf-8")
    args = driver.parse_args([str(wo), "--live", "--run-dir",
                              str(tmp_path / "r"), "--provider",
                              "../../evil"])
    rc = driver.run_exec(args, "live", wo, wo.read_bytes(),
                         adapter=FakeAdapter(),
                         dispatch_client=FakeDispatchClient())
    assert rc == driver.EXIT_RUN_FAILED
    assert "unknown provider" in capsys.readouterr().err


def test_c18b_hostile_adapter_provider_id(tmp_path, monkeypatch):
    """An adapter whose provider_id is hostile aborts the run via the
    guard (_GuardAbort) -- quota is never spent from a wrong pool."""
    import driver
    from driver_dispatch import FakeAdapter, FakeDispatchClient
    monkeypatch.chdir(tmp_path)
    wo = tmp_path / "wo.txt"
    wo.write_text("Objective: X.\n\nDevelopment rules:\n- Preserve existing work.\n\n"
                  "Goal 1 [implement]: Do it.\nDone-When: done\n",
                  encoding="utf-8")

    class _HostileProviderAdapter(FakeAdapter):
        provider_id = "../../evil"

    args = driver.parse_args([str(wo), "--live", "--run-dir",
                              str(tmp_path / "r")])
    rc = driver.run_exec(args, "live", wo, wo.read_bytes(),
                         adapter=_HostileProviderAdapter(),
                         dispatch_client=FakeDispatchClient())
    assert rc == driver.EXIT_RUN_FAILED


# ---------------------------------------------------------------------------
# C18-003: duplicate member ids in tier-2 bundles (HELD -- pin contract)
# ---------------------------------------------------------------------------

def test_c18c_dup_members_deterministic():
    """Duplicate member ids are redundant, not contradictory:
    check_t2_consistency uses set semantics -- deterministic pass, and
    the evidence set does not multiply."""
    from checks import check_t2_consistency
    bundle = {"task_id": "b1", "tier": 2,
              "item_ids": ["u1", "u1", "u2"],
              "comparisons": []}
    artifacts = [{"item_id": "u1", "content": "A"},
                 {"item_id": "u2", "content": "B"},
                 {"item_id": "b1", "content": "bundle out"}]
    r1 = check_t2_consistency(bundle, artifacts)
    r2 = check_t2_consistency(bundle, artifacts)
    assert r1.passed is True
    assert r1.to_dict() == r2.to_dict(), "must be deterministic"
    assert r1.measured["missing_items"] == []


def test_c18c_dup_refs_normalized():
    """t2_envelope normalizes t3_result_refs to a sorted set: duplicate
    member ids collapse deterministically at the envelope boundary, so
    the T2 worker can never see the same result twice."""
    from worker import t2_envelope
    bundle = {"bundle_id": "b1", "tier": 2,
              "t3_result_refs": ["u2", "u1", "u1", "u2"],
              "shared_context_refs": []}
    t3_results = {
        "u1": {"artifact_ref": "a1",
               "receipt": {"receipt_id": "r1"}},
        "u2": {"artifact_ref": "a2",
               "receipt": {"receipt_id": "r2"}},
    }
    env = t2_envelope(bundle, t3_results, "prompt text", prompt_ref=None)
    assert env["context_scope"]["t3_result_refs"] == ["u1", "u2"]
    assert sorted(env["context_scope"]["t3_results"]) == ["u1", "u2"]


# ---------------------------------------------------------------------------
# C18-004: 1MB+ claim fields in receipts
# ---------------------------------------------------------------------------

def _one_alloc(tmp_path):
    """One real T3 allocation via parse -> partition -> assign."""
    from allocate import QuotaCoordinator, assign_tiered, schedule_order
    from partition import group_related, partition_checklist
    from workorder import parse_workorder, validate_parsed
    text = ("Objective: X.\n\nDevelopment rules:\n- Preserve existing work.\n"
            "- Reuse the existing stack.\n- Keep deterministic logic deterministic.\n"
            "- Do not exceed assigned resource limits.\n\n"
            "Goal 1 [implement]: Do it.\nDone-When: done\n")
    pw, errors = parse_workorder(text, created_by="c18")
    assert pw is not None and errors == []
    assert validate_parsed(pw)[0]
    pw_dict = pw.to_dict()
    units = partition_checklist(pw_dict)
    bundles = group_related(pw_dict, units)
    t3 = [dict(u, assignment_id=u["unit_id"]) for u in units]
    t2 = [dict(b, assignment_id=b["bundle_id"]) for b in bundles]
    coord = QuotaCoordinator(log_path=tmp_path / "quota.jsonl")
    allocs = assign_tiered(
        t3, t2, None, coord.snapshot(),
        govern_fn=lambda p: {"allowed": True,
                             "governor_receipt_ref": "gov-c18",
                             "reason_code": None},
        coordinator=coord)
    sched = schedule_order(allocs, {})
    assert len(sched) == 1
    return sched[0]


def test_c18d_huge_claim_field(tmp_path):
    """A 2MB failure_reason seals into a receipt, verifies, and
    serializes -- bounded time, no crash. Design note: claim fields are
    uncapped (bloat bounded only by max_attempts)."""
    from driver_dispatch import build_envelope
    from worker import run_unit, verify_receipt

    class _BigFailAdapter:
        def execute(self, envelope):
            raise RuntimeError("X" * 2_000_000)

    alloc = _one_alloc(tmp_path)
    env = build_envelope(alloc)
    t0 = time.monotonic()
    rec = run_unit(env, alloc, _BigFailAdapter(),
                   attempt_index=0,
                   artifact_dir=tmp_path / "artifacts")
    dt = time.monotonic() - t0
    assert rec.terminal_state == "failed"
    assert rec.receipt["failure_reason"].startswith("adapter_exception")
    assert len(rec.receipt["failure_reason"]) > 2_000_000
    # Failed attempts carry no artifact: the artifact binding is vacuous
    # ("" vs sha256(b"")), but every other binding must hold.
    assert verify_receipt(rec.receipt, env, b"") == [
        "artifact_sha256_mismatch"]
    line = json.dumps(rec.receipt, sort_keys=True)
    assert len(line) > 2_000_000
    assert dt < 30, f"huge claim took {dt:.1f}s"
