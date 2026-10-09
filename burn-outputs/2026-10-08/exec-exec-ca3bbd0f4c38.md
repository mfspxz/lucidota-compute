# Burn execution exec-ca3bbd0f4c38

- ts: 2026-10-08T20:12:26Z
- lane: nvidia
- task_id: task-2b60d0f1d7b9
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for cmd_claim in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: e5825931a4810cd2
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 25052
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-ca3bbd0f4c38"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-ca3bbd0f4c38.txt

## Output excerpt

#[cfg(test)]
mod tests_cmd_claim {
    use super::*;
    use std::collections::BTreeMap;
    use std::env;
    use std::fs;

    #[test]
    fn claim_success_first_time() {
        let mut kv = BTreeMap::new();
        kv.insert("id".into(), "alice".into());
        kv.insert("text".into(), "hello world".into());
        let code = cmd_claim(&kv);
        assert_eq!(code, ExitCode::from(0));
    }

    #[test]
    fn claim_duplicate_same_text() {
        let mut kv = BTreeMap::new();
        kv.insert("id".into(), "bob".into());
        kv.insert("text".into(), "foo".into());
        let _ = cmd_claim(&kv); // first claim
        let code = cmd_claim(&kv); // duplicate same text
        assert_eq!(code, ExitCode::from(0));
    }

    #[test]
    fn claim_duplicate_different_text_error() {
        let mut kv = BTreeMap::new();
        kv.insert("id".into(), "charlie".into());
        kv.insert("text".into(), "first".into());
        let _ = cmd_claim(&kv);
        kv.insert("text".into(), "second".into());
        let code = cmd_claim(&kv);
        assert_eq!(code, ExitCode::from(4));
    }

    #[test]
    fn claim_missing_id_error() {
        let mut kv = BTreeMap::new();
        kv.insert("text".into(), "something".into());
        let code = cmd_claim(&kv);
        assert_eq!(code, ExitCode::from(2));
    }

    #[test]
    fn claim_load_failure_error() {
        // Force load() to fail by pointing LEDGER_PATH at a directory.
        let tmp_dir = env::temp_dir();
        let bogus = tmp_dir.join("ledger_load_fail_dir");
        let _ = fs::create_dir_all(&bogus);
        env::set_var("LEDGER_PATH", bogus);

        let mut kv = BTreeMap::new();
        kv.insert("id".into(), "fail".into());
        kv.insert("text".into(), "txt".into());
        let code = cmd_claim(&kv);
        env::remove_var("LEDGER_PATH");
        // load() returns its Err(c) directly, so we expect a non‑zero ExitCode.
        assert_ne!(code, ExitCode::from(0));
    }

    #[test]
    fn claim_adversarial_input() {
        let mut kv = BTreeMap::new();
        // id containing control characters, extremely long text, and a weird tags string.
        kv.insert("id".into(), "\x00\x01\x02".into());
        kv.insert(
            "text".into(),
            std::iter::repeat('z').take(50_000).collect::<String>(),
        );
        kv.insert(
            "tags".
