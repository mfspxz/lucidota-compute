# Burn execution exec-f0d5b4812ab5

- ts: 2026-10-08T20:15:16Z
- lane: nvidia
- task_id: task-8243c31e418e
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for ledger_path in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 7c4e082420168f3a
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 17004
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-f0d5b4812ab5"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-f0d5b4812ab5.txt

## Output excerpt

#[cfg(test)]
mod tests_ledger_path {
    use super::ledger_path;
    use std::env;
    use std::ffi::OsString;
    use std::os::unix::ffi::OsStringExt;

    #[test]
    fn test_default_when_unset() {
        env::remove_var("PL_LEDGER");
        assert_eq!(ledger_path(), "/home/hatch/workspace/proof-ledger/ledger.jsonl");
    }

    #[test]
    fn test_returns_env_when_set() {
        env::set_var("PL_LEDGER", "/custom/ledger.jsonl");
        assert_eq!(ledger_path(), "/custom/ledger.jsonl");
        env::remove_var("PL_LEDGER");
    }

    #[test]
    fn test_returns_empty_string_when_env_empty() {
        env::set_var("PL_LEDGER", "");
        assert_eq!(ledger_path(), "");
        env::remove_var("PL_LEDGER");
    }

    #[test]
    fn test_returns_default_when_env_non_unicode() {
        let mut bytes = Vec::new();
        bytes.push(0xff); // invalid UTF-8
        let os_val = OsString::from_vec(bytes);
        env::set_var("PL_LEDGER", &os_val);
        assert_eq!(ledger_path(), "/home/hatch/workspace/proof-ledger/ledger.jsonl");
        env::remove_var("PL_LEDGER");
    }

    #[test]
    fn test_adversarial_path_traversal() {
        env::set_var("PL_LEDGER", "../../etc/passwd");
        assert_eq!(ledger_path(), "../../etc/passwd");
        env::remove_var("PL_LEDGER");
    }

    #[test]
    fn test_multiple_sets() {
        env::set_var("PL_LEDGER", "/first");
        assert_eq!(ledger_path(), "/first");
        env::set_var("PL_LEDGER", "/second");
        assert_eq!(ledger_path(), "/second");
        env::remove_var("PL_LEDGER");
    }
}
