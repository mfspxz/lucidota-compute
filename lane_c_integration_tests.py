"""Lane C integration tests (NIM 296 rows 218-234, cycles C1 reverify + C2 adversarial).

Each test pair binds one row's adjudicated claim to executed behavior in a
temp-isolated fixture. Run: python3 lane_c_integration_tests.py
Exit 0 iff all pass; prints one line per row/cycle for the integration ledger.
"""
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
TMP = Path(tempfile.mkdtemp(prefix="lane-c-compute-"))

import budget
import contracts
import court
import dispatch as D
import envelope as E
import errors
import governor
import independent_verifier as iv
import integrity as I
import ledger as L
import merge
import nvidia_rpm
import queue as Q
import recovery
import registry as R
import router
import warroom

RESULTS = []


def check(slot, cond, detail=""):
    RESULTS.append((slot, bool(cond), detail))
    if not cond:
        raise AssertionError(f"{slot}: {detail}")


def task(**kw):
    kw.setdefault("task_class", "inference")
    return contracts.TaskFeatures(**kw)


# Row 218 queue claim CAS + lease reap
def row218():
    Q.QUEUE_PATH = TMP / "q218.jsonl"
    rec = Q.add("obj", "art.md")
    v = Q.claim(rec["task_id"], "lane-a", ttl_seconds=10, now=1000.0)
    check("C1-R218", v is not None and Q.pending() == [], "claim wins, leaves pending")
    check("C2-R218", Q.claim(rec["task_id"], "lane-b", now=1001.0) is None,
          "second claimant loses CAS")
    reaped = Q.reap_expired(now=2000.0)
    check("C2-R218", reaped and Q.pending()[0]["task_id"] == rec["task_id"],
          "expired lease requeued")


# Row 219 router deterministic replay
def row219():
    t = task(extra={"purpose": "lane-c-test"})
    a = router.decide(t, evaluation_time="2026-12-24T00:00:00Z")
    b = router.decide(t, evaluation_time="2026-12-24T00:00:00Z")
    check("C1-R219", a["decision_hash"] == b["decision_hash"]
          and a["selected_plan"] == b["selected_plan"], "replay-identical decision")
    c = router.decide(task(task_class="code", extra={"purpose": "lane-c-test"}),
                      evaluation_time="2026-12-24T00:00:00Z")
    check("C2-R219", c["decision_hash"] != a["decision_hash"],
          "different task binds different decision hash")


# Row 220 governor fail-closed codify + loop guard
def row220():
    check("C1-R220", governor._codify("budget: spent") == "BUDGET_EXCEEDED"
          and governor.MAX_GOVERN_DEPTH == 3, "known reason codified")
    check("C2-R220", governor._codify("novel reason xyz") == "UNMAPPED_REASON",
          "unknown reason fail-closed, no silent LOW_EXPECTED_UTILITY")
    out = governor.govern(task(), _depth=governor.MAX_GOVERN_DEPTH)
    check("C2-R220", out["governance"]["loop_guard"] is True
          and out["decision"].chosen_source is None, "recursion depth refused")


# Row 221 registry measured-only feasibility
def row221():
    src = contracts.ComputeSource(identity=contracts.SourceIdentity(
        source_id="s1", provider_id="p1", adapter_id="a1"))
    t = task(extra={"required_capabilities": ["code"]})
    ok, no = R.feasible(t, {"s1": src})
    check("C1-R221", ok == [] and "missing measured capability" in no["s1"],
          "unmeasured capability infeasible")
    ok2, _ = R.feasible(task(extra={"needs_write": True}), {"s1": src})
    check("C2-R221", ok2 == [], "needs_write without authority infeasible")


# Row 222 budget classification fail-closed
def row222():
    check("C1-R222", budget.check("local:x", None)[0] is True,
          "non-scarce source allowed")
    check("C2-R222", budget.check("nvidia:x", None, used=0)[0] is False,
          "unclassified NVIDIA call refused")
    bad = task(task_class="UNCLASSIFIED", extra={"purpose": "x"})
    check("C2-R222", budget.check("nvidia:x", bad, used=0)[0] is False,
          "UNCLASSIFIED task_class refused")


# Row 223 integrity hash chain tamper
def row223():
    p = TMP / "chain223.jsonl"
    I.append_chained(p, {"a": 1})
    I.append_chained(p, {"a": 2})
    check("C1-R223", I.verify_chain(p) == (True, -1), "clean chain verifies")
    lines = p.read_text().splitlines()
    d = json.loads(lines[0]); d["a"] = 99
    p.write_text(json.dumps(d) + "\n" + lines[1] + "\n")
    ok, bad = I.verify_chain(p)
    check("C2-R223", ok is False and bad == 1, "tampered first record detected at line 1")


# Row 224 ledger identity gate
def row224():
    L.LEDGER_PATH = TMP / "exec224.jsonl"
    L.ENVELOPES_PATH = TMP / "env224.jsonl"
    ex = contracts.Execution(source_id="lane-c", request_hash="abc123",
                             input_ref="in", status="ok")
    rec = L.record(ex)
    check("C1-R224", rec.get("_record_hash") and L.count() >= 1,
          "identified execution chained")
    for bad in (contracts.Execution(source_id="", request_hash="x"),
                contracts.Execution(source_id="s", request_hash=""),
                contracts.Execution(source_id="s", request_hash="x",
                                    raw_output_ref="out")):
        try:
            L.record(bad)
            check("C2-R224", False, "unidentified execution accepted")
        except L.UnidentifiedExecutionError:
            pass
    check("C2-R224", True, "identity/provenance gate rejects all three")


# Row 225 envelope canonical + tamper
def row225():
    check("C1-R225", E.canonical({"b": 1, "a": [True, 2]}) == '{"a":[true,2],"b":1}',
          "canonical sort_keys compact, bool preserved")
    e = E.wrap("lane-c", "c225", "claimed", {"n": 1}, ts="2026-12-24T00:00:00Z")
    E.verify(e)
    for bad in ({"x": 1.5}, {"x": 2 ** 63}):
        try:
            E.canonical(bad)
            check("C2-R225", False, f"accepted {bad}")
        except E.EnvelopeError:
            pass
    e2 = dict(e); e2["payload"] = {"n": 2}
    try:
        E.verify(e2)
        check("C2-R225", False, "tampered envelope verified")
    except E.EnvelopeError:
        check("C2-R225", True, "float/i64/tamper all rejected")


# Row 226 dispatch lifecycle + duplicate-open refusal
def row226():
    D.DISPATCHES_PATH = TMP / "disp226.jsonl"
    Q.QUEUE_PATH = TMP / "q226.jsonl"
    rec = D.create_dispatch(None, task_id="t226", expected_artifact="a.md",
                            source="lane-c")
    check("C1-R226", D.open_dispatch_for("t226") is not None,
          "dispatch open and findable")
    dup = D.create_dispatch_if_no_open(None, task_id="t226",
                                       expected_artifact="a.md", source="lane-c")
    check("C2-R226", dup == (rec.dispatch_id, False),
          f"existing open dispatch reused, none minted: {dup}")


# Row 227 recovery torn-tail truncation
def row227():
    p = TMP / "rec227.jsonl"
    I.append_chained(p, {"a": 1})
    I.append_chained(p, {"a": 2})
    with open(p, "a") as f:
        f.write('{"a": 3, "torn')  # crash mid-write
    rep = recovery.recover_chained_log(p)
    check("C1-R227", rep["chain_ok_after"] and rep["truncated_lines"] >= 1,
          f"torn tail truncated loud: {rep}")
    check("C2-R227", I.verify_chain(p)[0] is True
          and recovery.recover_chained_log(p)["truncated_lines"] == 0,
          "recovered log verifies; second recovery is no-op")


# Row 228 court derive_status
def row228():
    out = court.derive_status([], "c-unfiled-228")
    check("C1-R228", out["verdict"] == "UNKNOWN",
          "unfiled claim cannot verdict")
    gates = [set(court.REQUIRED_GATES[k]) for k in sorted(court.REQUIRED_GATES)]
    check("C2-R228", all(gates[i] <= gates[i + 1] for i in range(len(gates) - 1)),
          "required gates monotonic in classification")


# Row 229 independent verifier independence (consumer claim DISPROVEN in shard;
# integration = executable independence contract, not a fake consumer wire)
def row229():
    defs = iv._gate_defs()
    names = [d["gate"] for d in defs]
    check("C1-R229", len(names) == len(set(names)) and "independent" in names,
          "gate defs unique incl. independent")
    import ast
    tree = ast.parse(Path(iv.__file__).read_text())
    imported = {a.name.split(".")[0] for n in ast.walk(tree)
                if isinstance(n, ast.Import) for a in n.names}
    imported |= {n.module.split(".")[0] for n in ast.walk(tree)
                 if isinstance(n, ast.ImportFrom) and n.module}
    called = {n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute)}
    check("C1-R229", "court" not in imported
          and "derive_status" not in called
          and "request_completion_review" not in called,
          f"verifier imports={sorted(imported)}: no court judgment path")


# Row 230 merge ownership fail-closed
def row230():
    check("C1-R230", merge.OWNERSHIP and all(
        isinstance(v, list) and v for v in merge.OWNERSHIP.values()),
        "ownership registry non-empty per branch")
    check("C2-R230", merge.gate_naming("not-a-war-branch") is False,
          "unregistered/misnamed branch refused at G1")


# Row 231 errors three-state loading
def row231():
    val, warns = errors.load_json(TMP / "missing231.json")
    check("C1-R231", val is None and warns and warns[0].kind == "missing",
          "missing degrades with warning, not crash")
    p = TMP / "corrupt231.json"; p.write_text("{nope")
    try:
        errors.load_json(p)
        check("C2-R231", False, "corrupt JSON accepted")
    except errors.CorruptInput as e:
        check("C2-R231", isinstance(e, errors.InputError),
              "corrupt raises CorruptInput chaining InputError")


# Row 232 warroom pack (C2 already integrated-seeded; C1 here)
def row232():
    out = warroom.pack({"mission": "do x", "evidence": [("e1", "label", "body")]})
    check("C1-R232", "MISSION" in out and "EVIDENCE INDEX" in out
          and "SELF-AUDIT" in out and "NEXT_ACTIONS" in out,
          "sections + evidence + boilerplate emitted")
    empty = warroom.pack({"mission": "  ", "known facts": {}, "evidence": []})
    check("C1-R232", "MISSION" not in empty and "KNOWN FACTS" not in empty
          and "SELF-AUDIT" in empty, "empty sections omitted, never padded")


# Row 234 NVIDIA RPM limiter
def row234():
    nvidia_rpm.STATE_PATH = TMP / "rpm234.json"
    nvidia_rpm.LOCK_PATH = TMP / "rpm234.lock"
    nvidia_rpm.set_rpm_limit(3, reason="lane-c test", now=1000.0)
    got = [nvidia_rpm.acquire(now=1000.0)[0] for _ in range(4)]
    check("C1-R234", got == [True, True, True, False],
          f"sliding window admits limit then denies: {got}")
    check("C2-R234", nvidia_rpm.acquire(now=1061.0)[0] is True,
          "window expiry re-admits")
    state = json.loads(Path(nvidia_rpm.STATE_PATH).read_text())
    state["rpm_limit"] = 100000
    Path(nvidia_rpm.STATE_PATH).write_text(json.dumps(state))
    ok, view = nvidia_rpm.acquire(now=1062.0)
    check("C2-R234", ok is False, f"forged rpm_limit denied corrupt: {view}")


if __name__ == "__main__":
    for fn in (row218, row219, row220, row221, row222, row223, row224, row225,
               row226, row227, row228, row229, row230, row231, row232, row234):
        fn()
    seen = {}
    for slot, ok, detail in RESULTS:
        seen[slot] = seen.get(slot, True) and ok
        print(f"{'PASS' if ok else 'FAIL'} {slot} {detail}")
    print(f"lane-c compute: {sum(seen.values())}/{len(seen)} slots, "
          f"{len(RESULTS)} checks")
    sys.exit(0 if all(seen.values()) else 1)
