# Burn execution exec-8de94147fb37

- ts: 2026-10-09T03:13:29Z
- lane: verify
- task_id: task-56a9a411cfa3
- kind: verify_cmd (round 0)
- objective: run pl-cargo-test (local verification)
- task_class: code_execution value: 0.6
- governor_chosen: local/local-subprocess@3.12.3
- strategy: single
- decision_hash: 06d1eaf5995f6a8c
- decision_reason: chose local/local-subprocess@3.12.3: priority=P2, effective_quality=0.453 (subprocess quality 0.647 x reliability UNKNOWN (0.7) = 0.453 [subprocess-quality-live-2026-10-08.json]), waste_avoidance=no, strategy=single, policy=gov-1.1
- preference_outcome: none
- executed_on: local-subprocess
- status: error latency_ms: 10737
- verification: {"method": "unit_test", "passed": false, "status": "error", "execution_id": "exec-8de94147fb37"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-8de94147fb37.txt

## Output excerpt

--- stdout ---

running 42 tests
..........................................
test result: ok. 42 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.06s


running 0 tests

test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s


running 12 tests
..claimed p3-c0
claimed p2-c0
claimed p0-c0
claimed p1-c0
claimed p1-c1
claimed p2-c1
claimed p0-c1
claimed p0-c2
claimed p3-c1
claimed p0-c3
claimed p2-c2
claimed p3-c2
claimed p1-c2
claimed p0-c4
claimed p1-c3
claimed p2-c3
claimed p3-c3
claimed p1-c4
claimed p3-c4
claimed p2-c4
claimed p1-c5
claimed p0-c5
claimed p3-c5
claimed p2-c5
claimed p1-c6
claimed p3-c6
claimed p3-c7
claimed p3-c8
claimed p3-c9
claimed p0-c6
claimed p2-c6
claimed p1-c7
claimed p0-c7
claimed p1-c8
claimed p2-c7
claimed p1-c9
claimed p2-c8
claimed p0-c8
claimed p2-c9
claimed p0-c9
..........
test result: ok. 12 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 1.96s


running 4 tests
....
test result: ok. 4 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.61s


running 5 tests
. 1/5
t009_2_real_ledger_differential --- FAILED
.. 4/5
t009_3_no_torn_reads --- FAILED

failures:

---- t009_2_real_ledger_differential stdout ----

thread 't009_2_real_ledger_differential' (185059) panicked at tests/projection.rs:193:5:
assertion `left == right` failed
  left: 18
 right: 17
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace

---- t009_3_no_torn_reads stdout ----

thread 't009_3_no_torn_reads' (185072) panicked at tests/projection.rs:318:5:
assertion `left == right` failed: torn/inconsistent reads observed
  left: 600
 right: 0


failures:
    t009_2_real_ledger_differential
    t009_3_no_torn_reads

test result: FAILED. 3 passed; 2 failed; 0 ignored; 0 measured; 0 filtered out; finished in 2.45s


--- stderr ---
warning: function `tail_hash` is never used
  --> src/ledger.rs:83:4
   |
83 | fn tail_hash(entries: &[Map<String, Value>]) -> String {
   |    ^^^^^^^^^
   |
   = note: `#[warn(dead_code)]` (part of `#[warn(unused)]`) on by default

error: test failed, to rerun pass `--test projection`


