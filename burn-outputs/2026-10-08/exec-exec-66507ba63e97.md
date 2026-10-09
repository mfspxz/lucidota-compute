# Burn execution exec-66507ba63e97

- ts: 2026-10-08T20:45:14Z
- lane: nvidia
- task_id: task-132c4ca87448
- kind: testgen_rs (round 8)
- objective: generate 6 unit tests for floats_rejected in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 78cb476f80e256ae
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14363
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-66507ba63e97"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-66507ba63e97.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_floats_rejected {
    use super::*;
    use serde_json::json;

    #[test]
    fn happy_path_integer_accepted() {
        assert!(canonical(&json!({"x": 42})).is_ok());
    }

    #[test]
    fn happy_path_bool_accepted() {
        assert!(canonical(&json!({"flag": true})).is_ok());
    }

    #[test]
    fn boundary_float_zero_rejected() {
        assert!(canonical(&json!({"x": 0.0})).is_err());
    }

    #[test]
    fn error_path_nested_float() {
        assert!(canonical(&json!({"a": {"b": 3.14}})).is_err());
    }

    #[test]
    fn error_path_array_with_float() {
        assert!(canonical(&json!([1, 2.5, 3])).is_err());
    }

    #[test]
    fn adversarial_float_as_string_key() {
        let v = json!({ "1.5": "value" });
        assert!(canonical(&v).is_ok(), "keys are strings, should be accepted");
    }
}
```
