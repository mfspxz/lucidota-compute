# Burn execution exec-c09027d7bb84

- ts: 2026-10-08T20:15:05Z
- lane: nvidia
- task_id: task-b14ad04dea21
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for floats_rejected in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 376e8f3c42bb2cf2
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21923
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-c09027d7bb84"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-c09027d7bb84.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_floats_rejected {
    use super::*;
    use serde_json::json;

    #[test]
    fn floats_rejected_integer_values_accepted() {
        // Integer numbers should canonicalize successfully
        assert!(canonical(&json!({"x": 42})).is_ok());
        assert!(canonical(&json!({"x": -7})).is_ok());
        assert!(canonical(&json!({"x": 0})).is_ok());
    }

    #[test]
    fn floats_rejected_boundary_subnormal_and_zero() {
        // Subnormal positive float should be rejected
        assert!(canonical(&json!({"x": f64::MIN_POSITIVE})).is_err());
        // Negative subnormal
        assert!(canonical(&json!({"x": -f64::MIN_POSITIVE})).is_err());
        // Zero as float (0.0) – treat as float, expect error
        assert!(canonical(&json!({"x": 0.0})).is_err());
        // Negative zero
        assert!(canonical(&json!({"x": -0.0})).is_err());
    }

    #[test]
    fn floats_rejected_special_values() {
        // NaN, infinities should be rejected
        assert!(canonical(&json!({"x": f64::NAN})).is_err());
        assert!(canonical(&json!({"x": f64::INFINITY})).is_err());
        assert!(canonical(&json!({"x": f64::NEG_INFINITY})).is_err());
    }

    #[test]
    fn floats_rejected_nested_floats_in_arrays() {
        // Array containing a float should cause error
        assert!(canonical(&json!({"arr": [1, 2.5, 3]})).is_err());
        // Object with float inside nested object
        assert!(canonical(&json!({"outer": {"inner": 3.14}})).is_err());
    }

    #[test]
    fn floats_rejected_adversarial_malformed_input() {
        // Hostile caller provides non‑numeric JSON values; these should not be
        // mistakenly rejected as floats.
        assert!(canonical(&json!({"x": "not a number"})).is_ok());
        assert!(canonical(&json!({"x": true})).is_ok());
        assert!(canonical(&json!({"x": null})).is_ok());
        // Float encoded as a string is still a string, not a float
        assert!(canonical(&json!({"x": "1.5"})).is_ok());
        // Float hidden in an object key (keys are strings) should be ok
        assert!(canonical(&json!({"1.5": "value"})).is_ok());
    }
}
```
