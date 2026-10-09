# Burn execution exec-7ff60284b279

- ts: 2026-10-08T20:19:47Z
- lane: nvidia
- task_id: task-062e697c8bb7
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for ledger_path in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 70a7dff4bf8f505a
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21693
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-7ff60284b279"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-7ff60284b279.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_ledger_path {
    use super::*;
    use std::env;
    use std::fs;
    use tempfile::TempDir;

    #[test]
    fn test_ledger_path_default() {
        env::remove_var("PL_LEDGER");
        assert_eq!(ledger_path(), "/home/hatch/workspace/proof-ledger/ledger.jsonl");
    }

    #[test]
    fn test_ledger_path_env_set() {
        env::set_var("PL_LEDGER", "/custom/path/ledger.jsonl");
        assert_eq!(ledger_path(), "/custom/path/ledger.jsonl");
        env::remove_var("PL_LEDGER");
    }

    #[test]
    fn test_ledger_path_empty_string() {
        env::set_var("PL_LEDGER", "");
        assert_eq!(ledger_path(), "");
        env::remove_var("PL_LEDGER");
    }

    #[test]
    fn test_read_strict_missing_file_returns_empty() {
        let dir = TempDir::new().expect("temp dir");
        let path = dir.path().join("nonexistent.jsonl");
        env::set_var("PL_LEDGER", path.to_str().unwrap());
        let result = read_strict();
        assert!(result.is_ok());
        assert_eq!(result.unwrap(), Vec::<Map<String, Value>>::new());
        env::remove_var("PL_LEDGER");
    }

    #[test]
    fn test_read_strict_truncated_file_error() {
        let dir = TempDir::new().expect("temp dir");
        let path = dir.path().join("ledger.jsonl");
        fs::write(&path, r#"{"schema":1,"hash":"abc"}"#).expect("write");
        env::set_var("PL_LEDGER", path.to_str().unwrap());
        let err = read_strict().expect_err("expected truncation error");
        match err {
            LedgerError::Corrupt { line, msg } => {
                assert
