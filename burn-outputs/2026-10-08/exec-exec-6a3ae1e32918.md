# Burn execution exec-6a3ae1e32918

- ts: 2026-10-08T20:59:03Z
- lane: nvidia
- task_id: task-9efdd05fe3e4
- kind: testgen_rs (round 12)
- objective: generate 6 unit tests for ledger_path in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 07aa49ef7c88bf77
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 46535
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-6a3ae1e32918"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-6a3ae1e32918.txt

## Output excerpt

#[cfg(test)]
mod tests_ledger_path {
    use super::{ledger_path, read_strict, LedgerError};
    use std::env;
    use std::fs::{self, OpenOptions};
    use std::io::Write;

    #[test]
    fn test_ledger_path_default() {
        env::remove_var("PL_LEDGER");
        assert_eq!(ledger_path(), "/home/hatch/workspace/proof-ledger/ledger.jsonl");
    }

    #[test]
    fn test_ledger_path_env_set() {
        env::set_var("PL_LEDGER", "/custom/ledger.jsonl");
        assert_eq!(ledger_path(), "/custom/ledger.jsonl");
        env::remove_var("PL_LEDGER");
    }

    #[test]
    fn test_ledger_path_env_empty() {
        env::set_var("PL_LEDGER", "");
        assert_eq!(ledger_path(), "");
        env::remove_var("PL_LEDGER");
    }

    #[test]
    fn test_read_strict_non_utf8_error() {
        let dir = env::temp_dir();
        let path = dir.join("test_non_utf8.jsonl");
        let mut f = OpenOptions::new()

