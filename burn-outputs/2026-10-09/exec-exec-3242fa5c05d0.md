# Burn execution exec-3242fa5c05d0

- ts: 2026-10-09T21:05:06Z
- lane: verify
- task_id: task-09d40e13a722
- kind: verify_cmd (round 0)
- objective: run canon-cargo-test (local verification)
- task_class: code_execution value: 0.6
- governor_chosen: local/local-subprocess@3.12.3
- strategy: single
- decision_hash: 223ba95eb6bf74d2
- decision_reason: chose local/local-subprocess@3.12.3: priority=P2, effective_quality=0.453 (subprocess quality 0.647 x reliability UNKNOWN (0.7) = 0.453 [subprocess-quality-live-2026-10-08.json]), waste_avoidance=no, strategy=single, policy=gov-1.1
- preference_outcome: none
- executed_on: local-subprocess
- status: success latency_ms: 9216
- verification: {"method": "unit_test", "passed": true, "status": "success", "execution_id": "exec-3242fa5c05d0"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-3242fa5c05d0.txt

## Output excerpt

--- stdout ---

running 17 tests
.................
test result: ok. 17 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 1.23s


running 4 tests
....
test result: ok. 4 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.02s


running 1 test
.
test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 2.06s


running 1 test
.
test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 2.37s


running 4 tests
....
test result: ok. 4 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.06s


running 1 test
.
test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.27s


running 0 tests

test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s


--- stderr ---
warning: unnecessary `unsafe` block
   --> src/store.rs:277:21
    |
277 |             let r = unsafe { libc_fsync(f.as_raw_fd()) };
    |                     ^^^^^^ unnecessary `unsafe` block
    |
    = note: `#[warn(unused_unsafe)]` (part of `#[warn(unused)]`) on by default

warning: function `anchor_for` is never used
  --> tests/common/mod.rs:70:8
   |
70 | pub fn anchor_for(id: &str, file: &str, line: u32) -> Option<&'static str> {
   |        ^^^^^^^^^^
   |
   = note: `#[warn(dead_code)]` (part of `#[warn(unused)]`) on by default

warning: function `check_anchor` is never used
  --> tests/common/mod.rs:80:8
   |
80 | pub fn check_anchor(
   |        ^^^^^^^^^^^^

warning: function `assert_anchor` is never used
   --> tests/common/mod.rs:118:8
    |
118 | pub fn assert_anchor(root: &Path, id: &str, file: &str, line: u32) {
    |        ^^^^^^^^^^^^^



