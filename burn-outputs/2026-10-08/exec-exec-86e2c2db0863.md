# Burn execution exec-86e2c2db0863

- ts: 2026-10-08T21:05:15Z
- lane: nvidia
- task_id: task-92aa3a5bf719
- kind: testgen_rs (round 14)
- objective: generate 6 unit tests for ledger_path in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: b2550de954c5a704
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 25268
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-86e2c2db0863"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-86e2c2db0863.txt

## Output excerpt

#[cfg(test)]
mod tests_ledger_path {
    use super::{ledger_path, read_strict, LedgerError};
    use std::env;
    use std::fs;
    use std::io;

    #[test]
    fn test_default_path() {
        env::remove_var("PL_LEDGER");
        assert_eq!(ledger_path(), "/home/hatch/workspace/proof-ledger/ledger.jsonl");
    }

    #[test]
    fn test_custom_path() {
        env::set_var("PL_LEDGER", "/tmp/custom_ledger.jsonl");
        assert_eq!(ledger_path(), "/tmp/custom_ledger.jsonl");
        env::remove_var("PL_LEDGER");
    }

    #[test]
    fn test_unicode_path() {
        let uni = "🦀🚀/ledger.jsonl";
        env::set_var("PL_LEDGER", uni);
        assert_eq!(ledger_path(), uni);
        env::remove_var("PL_LEDGER");
    }

    #[test]
    fn test_env_var_is_directory() {
        let dir = env::temp_dir().join("ledger_dir");
        fs::create_dir_all(&dir).expect("create dir");
        env::set_var("PL_LEDGER", dir.to_string_lossy().as_ref());
        match read_strict() {
            Err(LedgerError::Io(_)) => (),
            other => panic!("expected Io error, got {:?}", other),
        };
        env::remove_var("PL_LEDGER");
        let _ = fs::remove_dir(&dir);
    }

    #[test]
    fn test_env_var_empty_string() {
        env::set_var("PL_LEDGER", "");
        match read_strict() {
            Err(LedgerError::Io(_)) => (),
            other => panic!("expected Io error, got {:?}", other),
        };
        env::remove_var("PL_LEDGER");
    }

    #[test]
    fn test_adversarial_path_many_dotdot() {
        let mut path = String::from(".");
        for _ in 0..100 {
            path.push_str("/..");
        }
        path.push_str("/ledger.jsonl");
        env::set_var("PL_LEDGER", &path);
        assert_eq!(ledger_path(), path);
        env::remove_var("PL_LEDGER");
    }
}
