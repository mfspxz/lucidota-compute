# Burn execution exec-2c6bb2881cc8

- ts: 2026-10-09T03:45:57Z
- lane: verify
- task_id: task-0569ee0a28a4
- kind: verify_cmd (round 0)
- objective: run pl-cargo-test (local verification)
- task_class: code_execution value: 0.6
- governor_chosen: local/local-subprocess@3.12.3
- strategy: single
- decision_hash: 412d472ed77ddaa5
- decision_reason: chose local/local-subprocess@3.12.3: priority=P2, effective_quality=0.453 (subprocess quality 0.647 x reliability UNKNOWN (0.7) = 0.453 [subprocess-quality-live-2026-10-08.json]), waste_avoidance=no, strategy=single, policy=gov-1.1
- preference_outcome: none
- executed_on: local-subprocess
- status: error latency_ms: 7707
- verification: {"method": "unit_test", "passed": false, "status": "error", "execution_id": "exec-2c6bb2881cc8"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-2c6bb2881cc8.txt

## Output excerpt

--- stdout ---

--- stderr ---
error: mismatched closing delimiter: `}`
   --> src/projection.rs:988:7
    |
856 | ) -> Result<BuildReport, Error> {
    |                                 - closing delimiter possibly meant for this
...
988 |     Ok(BuildReport {
    |       ^ unclosed delimiter
...
994 | }
    | ^ mismatched closing delimiter

error: could not compile `pl` (lib) due to 1 previous error
error: could not compile `pl` (lib test) due to 1 previous error


