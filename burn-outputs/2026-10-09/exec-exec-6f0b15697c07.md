# Burn execution exec-6f0b15697c07

- ts: 2026-10-09T04:02:33Z
- lane: verify
- task_id: task-4f69a493c337
- kind: verify_cmd (round 0)
- objective: run pl-cargo-test (local verification)
- task_class: code_execution value: 0.6
- governor_chosen: local/local-subprocess@3.12.3
- strategy: single
- decision_hash: f5b195898b917e9c
- decision_reason: chose local/local-subprocess@3.12.3: priority=P2, effective_quality=0.453 (subprocess quality 0.647 x reliability UNKNOWN (0.7) = 0.453 [subprocess-quality-live-2026-10-08.json]), waste_avoidance=no, strategy=single, policy=gov-1.1
- preference_outcome: none
- executed_on: local-subprocess
- status: error latency_ms: 36261
- verification: {"method": "unit_test", "passed": false, "status": "error", "execution_id": "exec-6f0b15697c07"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-6f0b15697c07.txt

## Output excerpt

--- stdout ---

--- stderr ---
warning: function `tail_hash` is never used
  --> src/ledger.rs:83:4
   |
83 | fn tail_hash(entries: &[Map<String, Value>]) -> String {
   |    ^^^^^^^^^
   |
   = note: `#[warn(dead_code)]` (part of `#[warn(unused)]`) on by default

error[E0277]: `BuildReport` doesn't implement `Debug`
   --> tests/projection_incremental.rs:203:78
    |
203 |     let err = projection::build_incremental(&lp2, &out, "t1", None, &strict).unwrap_err();
    |                                                                              ^^^^^^^^^^ the trait `Debug` is not implemented for `BuildReport`
    |
note: required by a bound in `Result::<T, E>::unwrap_err`
   --> /rustc/b940084d7eb6a299eb4bfeb8e34901bc051e7ac4/library/core/src/result.rs:1323:4

For more information about this error, try `rustc --explain E0277`.
error: could not compile `pl` (test "projection_incremental") due to 1 previous error


