# Burn execution exec-4111d8c5d327

- ts: 2026-10-08T20:22:55Z
- lane: nvidia
- task_id: task-ae9fcb9995dd
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for ledger_path in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: e0c9d80b7e1d959b
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 16206
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-4111d8c5d327"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-4111d8c5d327.txt

## Output excerpt

#[cfg(test)]
mod tests_ledger_path {
    use super::{ledger_path, read_strict};
    use std::env;

    #[test]
    fn returns_default_when_var_unset() {
        env::remove_var("PL_LEDGER");
        assert_eq!(ledger_path(), "/home/hatch/workspace/proof-ledger/ledger.jsonl");
    }

    #[test]
    fn returns_custom_path_when_var_set() {
        env::set_var("PL_LEDGER", "/tmp/myledger.jsonl");
        assert_eq!(ledger_path(), "/tmp/myledger.jsonl");
        env::remove_var("PL_LEDGER");
    }

    #[test]
    fn returns_empty_string_when_var_set_to_empty() {
        env::set_var("PL_LEDGER", "");
        assert_eq!(ledger_path(), "");
        env::remove_var("PL_LEDGER");
    }

    #[test]
    fn returns_whitespace_path_when_var_set_to_spaces() {
        env::set_var("PL_LEDGER", "   ");
        assert_eq!(ledger_path(), "   ");
        env::remove_var("PL_LEDGER");
    }

    #[test]
    fn does_not_panic_on_very_long_env_value() {
        let long = "a".repeat(10_000);
        env::set_var("PL_LEDGER", &long);
        assert_eq!(ledger_path(), long);
        env::remove_var("PL_LEDGER");
    }

    #[test]
    fn adversarial_hostile_path_does_not_cause_panic_in_read_strict() {
        env::set_var("PL_LEDGER", "/tmp/ledger with\nnewline and\ttab");
        let path = ledger_path();
        assert_eq!(path, "/tmp/ledger with\nnewline and\ttab");
        // The call should not panic; it may return Ok or Err depending on file state.
        let _ = read_strict();
        env::remove_var("PL_LEDGER");
    }
}
