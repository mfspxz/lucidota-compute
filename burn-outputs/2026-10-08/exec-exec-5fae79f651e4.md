# Burn execution exec-5fae79f651e4

- ts: 2026-10-08T20:35:54Z
- lane: nvidia
- task_id: task-e5d5d7934014
- kind: testgen_rs (round 5)
- objective: generate 6 unit tests for ledger_path in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: bd147e6d6aad41fd
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21134
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-5fae79f651e4"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-5fae79f651e4.txt

## Output excerpt

#[cfg(test)]
mod tests_ledger_path {
    use super::ledger_path;
    use std::env;

    #[test]
    fn test_default_when_unset() {
        env::remove_var("PL_LEDGER");
        assert_eq!(ledger_path(), "/home/hatch/workspace/proof-ledger/ledger.jsonl");
    }

    #[test]
    fn test_returns_custom_path() {
        env::set_var("PL_LEDGER", "/tmp/my_ledger.jsonl");
        assert_eq!(ledger_path(), "/tmp/my_ledger.jsonl");
        env::remove_var("PL_LEDGER");
    }

    #[test]
    fn test_boundary_empty_string() {
        env::set_var("PL_LEDGER", "");
        assert_eq!(ledger_path(), "");
        env::remove_var("PL_LEDGER");
    }

    #[test]
    fn test_error_path_whitespace() {
        env::set_var("PL_LEDGER", "   leading and trailing spaces   ");
        assert_eq!(ledger_path(), "   leading and trailing spaces   ");
        env::remove_var("PL_LEDGER");
    }

    #[test]
    fn test_error_path_unicode() {
        env::set_var("PL_LEDGER", "🗂️📓🧾");
        assert_eq!(ledger_path(), "🗂️📓🧾");
        env::remove_var("PL_LEDGER");
    }

    #[test]
    fn test_adversarial_path_traversal() {
        env::set_var("PL_LEDGER", "../../../etc/passwd");
        assert_eq!(ledger_path(), "../../../etc/passwd");
        env::remove_var("PL_LEDGER");
    }
}
