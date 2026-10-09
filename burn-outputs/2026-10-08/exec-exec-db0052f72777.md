# Burn execution exec-db0052f72777

- ts: 2026-10-08T21:01:52Z
- lane: nvidia
- task_id: task-ba5efc59fcfc
- kind: testgen_rs (round 13)
- objective: generate 6 unit tests for ledger_path in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: fcaa41e98864e572
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19655
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-db0052f72777"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-db0052f72777.txt

## Output excerpt

#[cfg(test)]
mod tests_ledger_path {
    use super::ledger_path;
    use std::env;
    use std::ffi::OsString;
    #[cfg(unix)]
    use std::os::unix::ffi::OsStringExt;

    #[test]
    fn test_default_when_unset() {
        env::remove_var("PL_LEDGER");
        assert_eq!(ledger_path(), "/home/hatch/workspace/proof-ledger/ledger.jsonl");
    }

    #[test]
    fn test_returns_empty_string_when_set_to_empty() {
        env::set_var("PL_LEDGER", "");
        assert_eq!(ledger_path(), "");
        env::remove_var("PL_LEDGER");
    }

    #[test]
    fn test_returns_custom_path() {
        env::set_var("PL_LEDGER", "/tmp/test.ledger");
        assert_eq!(ledger_path(), "/tmp/test.ledger");
        env::remove_var("PL_LEDGER");
    }

    #[test]
    #[should_panic]
    fn test_panics_on_non_unicode_env_var() {
        #[cfg(unix)]
        {
            let invalid = OsString::from_vec(vec![0xfe, 0xff, 0xfd]);
            env::set_var("PL_LEDGER", &invalid);
            let _ = ledger_path();
        }
        #[cfg(not(unix))]
        {
            // On non-Unix platforms we cannot easily set invalid Unicode;
            // the test is skipped because the behavior is platform‑specific.
        }
    }

    #[test]
    fn test_does_not_panic_on_valid_unicode() {
        env::set_var("PL_LEDGER", "valid/path");
        let _ = ledger_path(); // should not panic
        env::remove_var("PL_LEDGER");
    }

    #[test]
    fn test_adversarial_huge_value() {
        let huge = "a".repeat(10_000_000);
        env::set_var("PL_LEDGER", &huge);
        let path = ledger_path();
        assert_eq!(path, huge);
        env::remove_var("PL_LEDGER");
    }
}
