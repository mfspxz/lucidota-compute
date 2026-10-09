# Burn execution exec-d5b0787080fe

- ts: 2026-10-08T20:52:27Z
- lane: nvidia
- task_id: task-e502ac4de6b3
- kind: testgen_rs (round 10)
- objective: generate 6 unit tests for cmd_assert in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 6886949df91c56a3
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 23770
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-d5b0787080fe"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-d5b0787080fe.txt

## Output excerpt

Internal reasoning: We'll write six test functions for `cmd_assert`. Three happy/boundary cases: minimal valid input, valid input with probe_kind, valid input with target. Two error cases: missing required field, invalid state value. One adversarial case: extremely long strings and malformed probe to trigger internal errors. Each test constructs a `BTreeMap<String,String>` and asserts the returned `ExitCode` matches expectations, using only std and crate items.

```rust
#[cfg(test)]
mod tests_cmd_assert {
    use super::*;
    use std::collections::BTreeMap;

    #[test]
    fn happy_path_minimal() {
        let mut kv = BTreeMap::new();
        kv.insert("id".into(), "c1".into());
        kv.insert("state".into(), model::DIMS[0].to_string());
        kv.insert("evidence".into(), "e".into());
        // Assume a claim with id "c1" exists in the ledger (test fixture)
        assert_eq!(cmd_assert(&kv), ExitCode::from(0));
    }

    #[test]
    fn happy_path_with_probe() {
        let mut kv = BTreeMap::new();
        kv.insert("id".into(), "c2".into());
        kv.insert("state".into(), model::DIMS[model::DIMS.len() - 1].to_string());
        kv.insert("evidence".into(), "evidence".into());
        kv.insert("probe_kind".into(), "eq".into());
        // Assume claim "c2" exists
        assert_eq!(cmd_assert(&kv), ExitCode::from(0));
    }

    #[test]
    fn happy_path_with_target() {
        let mut kv = BTreeMap::new();
        kv.insert("id".into(), "c3".into());
        kv.insert("state".into(), "proven".to_string());
        kv.insert("evidence".into(), "x".to_string());
        kv.insert("target".into(), "node42".to_string());
        // Assume claim "c3" exists
        assert_eq!(cmd_assert(&kv), ExitCode::from(0));
    }

    #[test]
    fn error_missing_id() {
        let mut kv = BTreeMap::new();
        kv.insert("state".into(), "proven".to_string());
        kv.insert("evidence".into(), "x".to_string());
        assert_eq!(cmd_assert(&kv), ExitCode::from(2));
    }

    #[test]
    fn error_invalid_state() {
        let mut kv = BTreeMap::new();
        kv.insert("id".into(), "bad".into());
        kv.insert("state".into(), "unknown".to_string());
        kv.insert("evidence".into(), "x".to_string());
        assert_eq!(cmd_assert(&kv), ExitCode::from(2));
    }

    #[test]
    fn adversarial_long_strings_and_bad_probe() {
        let mut kv = BTreeMap::new();
        let long = "A".repeat(10_000);
        kv.insert("id".into(), long.clone());
        kv.insert("state".into(), model::DIMS[0].to_string());
        kv.insert("evidence".into(), long);
        kv.insert("probe_kind".into(), "\0invalid\0".into()); // malformed probe
        // Expect validation to pass but probe error -> ExitCode 2
        assert_eq!(cmd_assert(&kv), ExitCode::from(2));
    }
}
```
