# Burn execution exec-9be95dfc6c1e

- ts: 2026-10-09T20:43:36Z
- lane: verify
- task_id: task-d04997557f4c
- kind: verify_cmd (round 0)
- objective: run pl-cargo-test (local verification)
- task_class: code_execution value: 0.6
- governor_chosen: local/local-subprocess@3.12.3
- strategy: single
- decision_hash: d09985c0f4dcecb5
- decision_reason: chose local/local-subprocess@3.12.3: priority=P2, effective_quality=0.453 (subprocess quality 0.647 x reliability UNKNOWN (0.7) = 0.453 [subprocess-quality-live-2026-10-08.json]), waste_avoidance=no, strategy=single, policy=gov-1.1
- preference_outcome: none
- executed_on: local-subprocess
- status: error latency_ms: 6308
- verification: {"method": "unit_test", "passed": false, "status": "error", "execution_id": "exec-9be95dfc6c1e"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-9be95dfc6c1e.txt

## Output excerpt

--- stdout ---

running 46 tests
..............................................
test result: ok. 46 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.04s


running 0 tests

test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s


running 3 tests
...
test result: ok. 3 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.17s


running 12 tests
..claimed p0-c0
claimed p3-c0
claimed p2-c0
claimed p1-c0
claimed p0-c1
claimed p3-c1
claimed p0-c2
claimed p3-c2
claimed p2-c1
claimed p3-c3
claimed p0-c3
claimed p1-c1
claimed p3-c4
claimed p0-c4
claimed p3-c5
claimed p0-c5
claimed p3-c6
claimed p0-c6
claimed p1-c2
claimed p2-c2
claimed p3-c7
claimed p0-c7
claimed p1-c3
claimed p2-c3
claimed p3-c8
claimed p0-c8
claimed p1-c4
claimed p2-c4
claimed p3-c9
claimed p0-c9
claimed p1-c5
claimed p2-c5
claimed p1-c6
claimed p2-c6
claimed p1-c7
claimed p1-c8
claimed p2-c7
claimed p1-c9
claimed p2-c8
claimed p2-c9
..........
test result: ok. 12 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 1.61s


running 4 tests
....
test result: ok. 4 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.16s


running 5 tests
t009_2_real_ledger_differential --- FAILED
t009_1_fixture_differential --- FAILED
...
failures:

---- t009_2_real_ledger_differential stdout ----

thread 't009_2_real_ledger_differential' (200274) panicked at tests/projection.rs:71:5:
assertion `left == right` failed: differential mismatch (real ledger)
  left: Object {"_meta": Object {"errors": Array [], "ledger_hash": String("94172eacc64237f7f9fc00dfe45814c106c7afa57b57f8391f302031350f73f5"), "ledger_records": Number(81)}, "claims": Object {"eval-001": Object {"actor": String("lucidota"), "assertions": Number(1), "first_observed_at": String("2026-10-09T08:54:15Z"), "id": String("eval-001"), "last_evidence": String("built OK"), "last_observed_at": String("2026-10-09T08:54:15Z"), "last_verification": Null, "probe_targets": Array [], "state": String("implemented"), "stub": Bool(false), "subject": String("dogfood"), "text": String("test claim"), "verifications": Number(0)}, "exchange-adversarial-20261009": Object {"actor": String("lucidota"), "assertions": Number(1), "first_observed_at": String("2026-10-09T09:27:44Z"), "id": String("exchange-adversarial-20261009"), "last_evidence": String("redteam2/ANALYSIS-2026-10-07.md: tally-manipulation battery COMPLETE (7 ballots, 10 vote completions); redteam2-ballot-forgery/FINDINGS.md; RT-SWEEP-2026-10-08-001 open (write-capable attacker vs unkeyed chain internals) — documented, not hidden."), "last_observed_at": String("2026-10-09T09:27:44Z"), "last_verification": Null, "probe_targets": Array [], "state": String("proven"), "stub": Bool(false), "subject": String("exchange adversarial testing"), "text": String(""), "verifications": Number(0)}, "exchange-benchmark-20261009": Object {"actor": String("lucidota"), "assertions": Number(1), "first_observed_at": 
