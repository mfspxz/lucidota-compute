# Burn execution exec-02cde3f682ec

- ts: 2026-10-08T20:59:10Z
- lane: nvidia
- task_id: task-8f4da127b162
- kind: testgen_rs (round 12)
- objective: generate 6 unit tests for cmd_assert in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: cd29610254fbeca9
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 34951
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-02cde3f682ec"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-02cde3f682ec.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_cmd_assert {
    use super::*;
    use std::collections::BTreeMap;
    use std::process::ExitCode;
    use serde_json::{Map, json};

    /// Helper to insert a claim entry so the assertion can find it.
    fn setup_claim(id: &str) {
        let mut m = Map::new();
        m.insert("kind".into(), json!("claim"));
        m.insert("id".into(), json!(id));
        let _ = ledger::append(m); // ignore setup errors – tests will fail if ledger unusable
    }

    #[test]
    fn happy_path_minimal() {
        let claim_id = "c1";
        setup_claim(claim_id);
        let mut kv = BTreeMap::new();
        kv.insert("id".into(), claim_id.into());
        kv.insert("state".into(), model::DIMS[0].to_string()); // first valid state
        kv.insert("evidence".into(), "ev".into());
        assert_eq!(cmd_assert(&kv), ExitCode::from(0));
    }

    #[test]
    fn happy_path_with_probe() {
        let claim_id = "c2";
        setup_claim(claim_id);
        let mut kv = BTreeMap::new();
        kv.insert("id".into(), claim_id.into());
        kv.insert("state".into(), "proven".into());
        kv.insert("evidence".into(), "evidence".into());
        kv.insert("probe_kind".into(), "test".into());
        kv.insert("probe_val".into(), "42".into());
        assert_eq!(cmd_assert(&kv), ExitCode::from(0));
    }

    #[test]
    fn happy_path_with_target() {
        let claim_id = "c3";
        setup_claim(claim_id);
        let mut kv = BTreeMap::new();
        kv.insert("id".into(), claim_id.into());
        kv.insert("state".into(), "refuted".into());
        kv.insert("evidence".into(), "e".into());
        kv.insert("target".into(), "some_target".into());
        assert_eq!(cmd_assert(&kv), ExitCode::from(0));
    }

    #[test]
    fn error_missing_id() {
        let mut kv = BTreeMap::new();
        kv.insert("state".into(), "proven".into());
        kv.insert("evidence".into(), "x".into());
        assert_eq!(cmd_assert(&kv), ExitCode::from(2));
    }

    #[test]
    fn error_invalid_state() {
        let mut kv = BTreeMap::new();
        kv.insert("id".into(), "bad".into());
        kv.insert("state".into(), "not_a_state".into());
        kv.insert("evidence".into(), "x".into());
        assert_eq!(cmd_assert(&kv), ExitCode::from(2));
    }

    #[test]
    fn adversarial_bad_probe() {
        let claim_id = "c4";
        setup_claim(claim_id);
        let mut kv = BTreeMap::new();
        kv.insert("id".into(), claim_id.into());
        kv.insert("state".into(), "proven".into());
        kv.insert("evidence".into(), "e".into());
        // Provide a probe_kind that will cause probe::from_kv to return Err
        kv.insert("probe_kind".into(), "".into()); // empty kind is likely invalid
        assert_eq!(cmd_assert(&kv), ExitCode::from(2));
    }
}
```
