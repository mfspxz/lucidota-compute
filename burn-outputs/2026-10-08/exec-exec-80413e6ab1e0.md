# Burn execution exec-80413e6ab1e0

- ts: 2026-10-08T20:36:59Z
- lane: nvidia
- task_id: task-df8d85172ba1
- kind: testgen_rs (round 5)
- objective: generate 6 unit tests for floats_rejected in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 91f7446013dbc261
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 24100
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-80413e6ab1e0"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-80413e6ab1e0.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_floats_rejected {
    use super::*;
    use serde_json::{json, from_str};

    #[test]
    fn accepts_integer() {
        assert!(canonical(&json!({"x": 42})).is_ok());
    }

    #[test]
    fn accepts_boolean() {
        assert!(canonical(&json!({"flag": true})).is_ok());
    }

    #[test]
    fn accepts_string() {
        assert!(canonical(&json!({"msg": "hello"})).is_ok());
    }

    #[test]
    fn rejects_fractional_float() {
        assert!(canonical(&json!({"x": 1.5})).is_err());
    }

    #[test]
    fn rejects_zero_float() {
        assert!(canonical(&json!({"x": 0.0})).is_err());
    }

    #[test]
    fn adversarial_nested_float() {
        let nested = json!({"a": {"b": {"c": 1.5}}});
        assert!(canonical(&nested).is_err());
    }
}
```
