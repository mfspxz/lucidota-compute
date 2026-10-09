# Burn execution exec-5a88fb993bc0

- ts: 2026-10-08T20:39:22Z
- lane: nvidia
- task_id: task-66efd6918987
- kind: testgen_rs (round 6)
- objective: generate 6 unit tests for ledger_path in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 041ac5b5e1b9fd80
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 34277
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-5a88fb993bc0"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-5a88fb993bc0.txt

## Output excerpt

#[cfg(test)]
mod tests_ledger_path {
    use super::ledger_path;
    use std::env;
    use std::ffi::OsString;

    #[test]
    fn ledger_path_returns_custom_when_set() {
        env::set_var("PL_LEDGER", "/tmp/custom.jsonl");
        assert_eq!(ledger_path(), "/tmp/custom.jsonl");
        env::remove_var("PL_LEDGER");
    }

    #[test]
    fn ledger_path_returns_default_when_unset() {
        env::remove_var("PL_LEDGER");
        assert_eq!(ledger_path(), "/home/hatch/workspace/proof-ledger/ledger.jsonl");
    }

    #[test]
    fn ledger_path_preserves_exact_value_including_spaces() {
        env::set_var("PL_LEDGER", "  /path with spaces  ");
        assert_eq!(ledger_path(), "  /path with spaces  ");
        env::remove_var("PL_LEDGER");
    }

    #[test]
    fn ledger_path_falls_back_to_default_on_non_unicode_env() {
        let bad = OsString::from_vec(vec![0x66, 0x6f, 0x6f, 0xFF]); // "foo"+invalid UTF-8
        env::set_var("PL_LEDGER", &bad);
        assert_eq!(ledger_path(), "/home/hatch/workspace/proof-ledger/ledger.jsonl");
        env::remove_var("PL_LEDGER");
    }

    #[test]
    fn ledger_path_does_not_panic_on_empty_env_var() {
        env::set_var("PL_LEDGER", "");
        assert_eq!(ledger_path(), "");
        env::remove_var("PL_LEDGER");
    }

    #[test]
    fn ledger_path_resists_hostile_input_no_sanitization() {
        let hostile = "../../../etc/passwd\n\t";
        env::set_var("PL_LEDGER", hostile);
        assert_eq!(ledger_path(), hostile);
        env::remove_var("PL_LEDGER");
    }
}
