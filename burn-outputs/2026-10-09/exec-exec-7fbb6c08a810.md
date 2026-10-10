# Burn execution exec-7fbb6c08a810

- ts: 2026-10-09T20:58:38Z
- lane: verify
- task_id: task-4cfbe8053bcf
- kind: verify_cmd (round 0)
- objective: run pl-cargo-test (local verification)
- task_class: code_execution value: 0.6
- governor_chosen: local/local-subprocess@3.12.3
- strategy: single
- decision_hash: db5d9e6701ea4af1
- decision_reason: chose local/local-subprocess@3.12.3: priority=P2, effective_quality=0.453 (subprocess quality 0.647 x reliability UNKNOWN (0.7) = 0.453 [subprocess-quality-live-2026-10-08.json]), waste_avoidance=no, strategy=single, policy=gov-1.1
- preference_outcome: none
- executed_on: local-subprocess
- status: error latency_ms: 6975
- verification: {"method": "unit_test", "passed": false, "status": "error", "execution_id": "exec-7fbb6c08a810"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-7fbb6c08a810.txt

## Output excerpt

--- stdout ---

running 46 tests
..............................................
test result: ok. 46 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.02s


running 0 tests

test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s


running 3 tests
...
test result: ok. 3 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.12s


running 12 tests
..claimed p0-c0
claimed p0-c1
claimed p1-c0
claimed p0-c2
claimed p2-c0
claimed p0-c3
claimed p3-c0
claimed p0-c4
claimed p1-c1
claimed p2-c1
claimed p0-c5
claimed p2-c2
claimed p3-c1
claimed p0-c6
claimed p3-c2
claimed p2-c3
claimed p1-c2
claimed p2-c4
claimed p0-c7
claimed p1-c3
claimed p3-c3
claimed p2-c5
claimed p0-c8
claimed p3-c4
claimed p0-c9
claimed p2-c6
claimed p1-c4
claimed p2-c7
claimed p3-c5
claimed p1-c5
claimed p2-c8
claimed p3-c6
claimed p2-c9
claimed p1-c6
claimed p3-c7
claimed p1-c7
claimed p1-c8
claimed p3-c8
claimed p3-c9
claimed p1-c9
..........
test result: ok. 12 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.83s


running 4 tests
....
test result: ok. 4 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.09s


running 5 tests
t009_1_fixture_differential --- FAILED
t009_2_real_ledger_differential --- FAILED
...
failures:

---- t009_1_fixture_differential stdout ----

thread 't009_1_fixture_differential' (14938) panicked at tests/projection.rs:71:5:
assertion `left == right` failed: differential mismatch (fixture)
  left: Object {"_meta": Object {"errors": Array [], "ledger_hash": String("h11"), "ledger_records": Number(11)}, "claims": Object {"a/b~c": Object {"actor": Null, "assertions": Number(0), "first_observed_at": String("2026-10-08T22:00:05Z"), "id": String("a/b~c"), "last_evidence": Null, "last_observed_at": String("2026-10-08T22:00:05Z"), "last_verification": Null, "probe_targets": Array [], "state": String("claimed"), "stub": Bool(false), "subject": Null, "text": Null, "verifications": Number(0)}, "c1": Object {"actor": String("a"), "assertions": Number(2), "first_observed_at": String("2026-10-08T22:00:00Z"), "id": String("c1"), "last_evidence": String("e2"), "last_observed_at": String("2026-10-08T22:00:03Z"), "last_verification": Object {"duration_ms": Number(5.5), "exit_code": Number(1), "observed_at": String(""), "result": String("pass")}, "probe_targets": Array [String("tgt1")], "state": String("deployed"), "stub": Bool(false), "subject": String("s"), "text": String("t"), "verifications": Number(2)}, "ghost": Object {"actor": Null, "assertions": Number(2), "first_observed_at": String("2026-10-08T22:00:04Z"), "id": String("ghost"), "last_evidence": String("eg2"), "last_observed_at": String("2026-10-08T22:00:06Z"), "last_verification": Null, "probe_targets": Array [String("tgt-g")], "state": String("implemented"), "stub": Bool(true), "subject": Null, "text": Null, "verifications": Number(0)}, "~1x": Object {"actor": Null, "assertions": Number(0), "first_ob
