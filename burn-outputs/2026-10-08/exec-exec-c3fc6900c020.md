# Burn execution exec-c3fc6900c020

- ts: 2026-10-08T20:45:37Z
- lane: nvidia
- task_id: task-e1f4f233b6c5
- kind: testgen_rs (round 8)
- objective: generate 6 unit tests for ledger_path in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: e1f87497d55411ad
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 22018
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-c3fc6900c020"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-c3fc6900c020.txt

## Output excerpt

#[cfg(test)]
mod tests_ledger_path {
    use super::*;
    use std::env;
    use std::fs;

    #[test]
    fn test_ledger_path_default() {
        env::remove_var("PL_LEDGER");
        assert_eq!(ledger_path(), "/home/hatch/workspace/proof-ledger/ledger.jsonl");
    }

    #[test]
    fn test_ledger_path_custom() {
        env::set_var("PL_LEDGER", "/tmp/custom_ledger.jsonl");
        assert_eq!(ledger_path(), "/tmp/custom_ledger.jsonl");
        env::remove_var("PL_LEDGER");
    }

    #[test]
    fn test_ledger_path_empty_env() {
        env::set_var("PL_LEDGER", "");
        assert_eq!(ledger_path(), "");
        env::remove_var("PL_LEDGER");
    }

    #[test]
    fn test_ledger_path_leads_to_empty_ledger_when_file_missing() {
        let missing = env::temp_dir().join("ledger_path_test_missing.jsonl");
        env::set_var("PL_LEDGER", missing.to_string_lossy().as_ref());
        let _ = fs::remove_file(&missing); // ensure absence
        let entries = read_strict().expect("read_strict should succeed");
        assert!(entries.is_empty());
        env::remove_var("PL_LEDGER");
        let _ = fs::remove_file(&missing);
    }

    #[test]
    fn test_ledger_path_leads_to_io_error_on_directory() {
        let dir = env::temp_dir().join("ledger_path_test_dir");
        let _ = fs::create_dir_all(&dir);
        env::set_var("PL_LEDGER", dir.to_string_lossy().as_ref());
        let err = read_strict().expect_err("reading a directory should fail");
        match err {
            LedgerError::Io(_) => {}
            other => panic!("expected Io error, got {:?}", other),
        }
        env::remove_var("PL_LEDGER");
        let _ = fs::remove_dir_all(&dir);
    }

    #[test]
    fn test_ledger_path_adversarial_long_string() {
        let long = "a".repeat(10_000);
        env::set_var("PL_LEDGER", &long);
        assert_eq!(ledger_path(), long);
        env::remove_var("PL_LEDGER");
    }
}
