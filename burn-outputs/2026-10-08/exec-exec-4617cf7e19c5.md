# Burn execution exec-4617cf7e19c5

- ts: 2026-10-08T21:11:38Z
- lane: nvidia
- task_id: task-9153dfca76d6
- kind: testgen_rs (round 16)
- objective: generate 6 unit tests for ledger_path in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 41ea6a78da42700a
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15273
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-4617cf7e19c5"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-4617cf7e19c5.txt

## Output excerpt

#[cfg(test)]
mod tests_ledger_path {
    use super::*;
    use std::env;
    use std::ffi::OsString;

    #[test]
    fn test_default_when_unset() {
        env::remove_var("PL_LEDGER");
        assert_eq!(ledger_path(), "/home/hatch/workspace/proof-ledger/ledger.jsonl");
    }

    #[test]
    fn test_custom_path_when_set() {
        env::set_var("PL_LEDGER", "/tmp/custom.jsonl");
        assert_eq!(ledger_path(), "/tmp/custom.jsonl");
        env::remove_var("PL_LEDGER");
    }

    #[test]
    fn test_empty_string_var_returns_empty() {
        env::set_var("PL_LEDGER", "");
        assert_eq!(ledger_path(), "");
        env::remove_var("PL_LEDGER");
    }

    #[test]
    fn test_non_utf8_env_var_falls_back_to_default() {
        let mut bad = OsString::with_capacity(3);
        bad.push(&[0x66, 0x6f, 0x80][..]); // invalid UTF-8 sequence
        env::set_var("PL_LEDGER", bad);
        assert_eq!(ledger_path(), "/home/hatch/workspace/proof-ledger/ledger.jsonl");
        env::remove_var("PL_LEDGER");
    }

    #[test]
    fn test_var_with_whitespace_is_preserved() {
        env::set_var("PL_LEDGER", "  /path/with spaces  ");
        assert_eq!(ledger_path(), "  /path/with spaces  ");
        env::remove_var("PL_LEDGER");
    }

    #[test]
    fn test_adversarial_very_long_var_does_not_panic() {
        let long = "x".repeat(10_000_000);
        env::set_var("PL_LEDGER", &long);
        assert_eq!(ledger_path(), long);
        env::remove_var("PL_LEDGER");
    }
}
