# Burn execution exec-de0d42e7bc92

- ts: 2026-10-08T21:15:14Z
- lane: nvidia
- task_id: task-b13f0abb798e
- kind: testgen_rs (round 17)
- objective: generate 6 unit tests for ledger_path in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: b7f7aa097bd4b792
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=no, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 34536
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-de0d42e7bc92"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-de0d42e7bc92.txt

## Output excerpt

#[cfg(test)]
mod tests_ledger_path {
    use super::ledger_path;
    use std::env;
    use std::ffi::OsString;

    #[test]
    fn test_default_when_unset() {
        env::remove_var("PL_LEDGER");
        assert_eq!(ledger_path(), "/home/hatch/workspace/proof-ledger/ledger.jsonl");
    }

    #[test]
    fn test_returns_custom_path() {
        env::set
