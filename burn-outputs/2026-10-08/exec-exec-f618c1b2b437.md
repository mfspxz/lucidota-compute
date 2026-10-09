# Burn execution exec-f618c1b2b437

- ts: 2026-10-08T20:26:26Z
- lane: nvidia
- task_id: task-e2d8643b4412
- kind: testgen_rs (round 2)
- objective: generate 6 unit tests for cmd_assert in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 3296bb596d7210c7
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 13897
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-f618c1b2b437"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-f618c1b2b437.txt

## Output excerpt

Internal reasoning: Outline test strategy – happy path with valid fields, boundary using first/last DIMS values, error paths for missing id and invalid state, adversarial test with bad probe_kind. Use std::collections::BTreeMap and crate items. Ensure each test compiles.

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
        kv.insert("evidence".into(), "e1".into());
        let _ = cmd_assert(&kv);
    }

    #[test]
    fn happy_path_boundary_first_dim() {
        let mut kv = BTreeMap::new();
        kv.insert("id".into(), "bound".into());
        kv.insert("state".into(), model::DIMS[0].to_string());
        kv.insert("evidence".into(), "ev".into());
        let _ = cmd_assert(&kv);
    }

    #[test]
    fn happy_path_boundary_last_dim() {
        let mut kv = BTreeMap::new();
        kv.insert("id".into(), "bound2".into());
        kv.insert("state".into(), model::DIMS[model::DIMS.len() - 1].to_string());
        kv.insert("evidence".into(), "ev".into());
        let _ = cmd_assert(&kv);
    }

    #[test]
    fn error_missing_id() {
        let mut kv = BTreeMap::new();
        kv.insert("state".into(), model::DIMS[0].to_string());
        kv.insert("evidence".into(), "x".into());
        assert_eq!(cmd_assert(&kv), ExitCode::from(2));
    }

    #[test]
    fn error_invalid_state() {
        let mut kv = BTreeMap::new();
        kv.insert("id".into(), "id".into());
        kv.insert("state".into(), "not_a_state".into());
        kv.insert("evidence".into(), "x".into());
        assert_eq!(cmd_assert(&kv), ExitCode::from(2));
    }

    #[test]
    fn adversarial_bad_probe() {
        let mut kv = BTreeMap::new();
        kv.insert("id".into(), "id".into());
        kv.insert("state".into(), model::DIMS[0].to_string());
        kv.insert("evidence".into(), "e".into());
        kv.insert("probe_kind".into(), "".into()); // likely invalid
        kv.insert("probe_value".into(), "x".into());
        // Expect error from probe parsing -> ExitCode::2
        assert_eq!(cmd_assert(&kv), ExitCode::from(2));
    }
}
```
