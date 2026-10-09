# Burn execution exec-fc738fb88fba

- ts: 2026-10-08T20:55:15Z
- lane: nvidia
- task_id: task-11c95bb5f6af
- kind: testgen_rs (round 11)
- objective: generate 6 unit tests for ledger_path in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 3fed07994fe14deb
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 17002
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-fc738fb88fba"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-fc738fb88fba.txt

## Output excerpt

#[cfg(test)]
mod tests_ledger_path {
    use super::ledger_path;
    use std::env;

    #[test]
    fn returns_env_when_set() {
        env::set_var("PL_LEDGER", "/custom/ledger.jsonl");
        assert_eq!(ledger_path(), "/custom/ledger.jsonl");
        env::remove_var("PL_LEDGER");
    }

    #[test]
    fn returns_default_when_unset() {
        env::remove_var("PL_LEDGER");
        assert_eq!(ledger_path(), "/home/hatch/workspace/proof-ledger/ledger.jsonl");
    }

    #[test]
    fn returns_empty_string_when_env_set_to_empty() {
        env::set_var("PL_LEDGER", "");
        assert_eq!(ledger_path(), "");
        env::remove_var("PL_LEDGER");
    }

    #[test]
    fn returns_default_when_env_invalid_utf8() {
        #[cfg(unix)]
        {
            use std::ffi::OsString;
            let mut bad = OsString::new();
            bad.push(vec![0x66, 0x6f, 0x6f, 0x80]); // "foo" + invalid continuation byte
            env::set_var("PL_LEDGER", &bad);
            assert_eq!(ledger_path(), "/home/hatch/workspace/proof-ledger/ledger.jsonl");
            env::remove_var("PL_LEDGER");
        }
        #[cfg(not(unix))]
        {
            env::remove_var("PL_LEDGER");
            assert_eq!(ledger_path(), "/home/hatch/workspace/proof-ledger/ledger.jsonl");
        }
    }

    #[test]
    fn preserves_whitespace_and_special_chars() {
        env::set_var("PL_LEDGER", "  /path with spaces/ledger.jsonl  ");
        assert_eq!(ledger_path(), "  /path with spaces/ledger.jsonl  ");
        env::remove_var("PL_LEDGER");
    }

    #[test]
    fn adversarial_long_path() {
        let long = "/".repeat(4096);
        env::set_var("PL_LEDGER", &long);
        assert_eq!(ledger_path(), long);
        env::remove_var("PL_LEDGER");
    }
}
