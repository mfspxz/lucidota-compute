# Burn execution exec-ae2941c9dc87

- ts: 2026-10-08T20:26:14Z
- lane: nvidia
- task_id: task-cba2ef62ce00
- kind: testgen_rs (round 2)
- objective: generate 6 unit tests for ledger_path in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 66d16796d3dabc64
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21626
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-ae2941c9dc87"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-ae2941c9dc87.txt

## Output excerpt

#[cfg(test)]
mod tests_ledger_path {
    use super::*;
    use std::env;
    use std::fs;
    use std::io::{Write};

    fn with_env<F>(key: &str, value: Option<&str>, f: F)
    where
        F: FnOnce(),
    {
        let old = env::var_os(key);
        match value {
            Some(v) => env::set_var(key, v),
            None => env::remove_var(key),
        }
        f();
        if let Some(old) = old {
            env::set_var(key, old);
        } else {
            env::remove_var(key);
        }
    }

    #[test]
    fn test_ledger_path_default() {
        with_env("PL_LEDGER", None, || {
            assert_eq!(ledger_path(), "/home/hatch/workspace/proof-ledger/ledger.jsonl");
        });
    }

    #[test]
    fn test_ledger_path_env_set() {
        with_env("PL_LEDGER", Some("/custom/ledger.jsonl"), || {
            assert_eq!(ledger_path(), "/custom/ledger.jsonl");
        });
    }

    #[test]
    fn test_ledger_path_env_empty() {
        with_env("PL_LEDGER", Some(""), || {
            assert_eq!(ledger_path(), "");
        });
    }

    #[test]
    fn test_read_strict_missing_file_returns_empty() {
        with_env("PL_LEDGER", Some("/tmp/nonexistent_ledger_12
