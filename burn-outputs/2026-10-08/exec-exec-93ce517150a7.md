# Burn execution exec-93ce517150a7

- ts: 2026-10-08T20:39:58Z
- lane: nvidia
- task_id: task-91bc161ee793
- kind: testgen_rs (round 6)
- objective: generate 6 unit tests for floats_rejected in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 16971a1865691585
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 8920
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-93ce517150a7"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-93ce517150a7.txt

## Output excerpt

#[cfg(test)]
mod tests_floats_rejected {
    use super::*;
    use serde_json::json;

    #[test]
    fn rejects_float_zero() {
        assert!(canonical(&json!({"x": 0.0})).is_err());
    }

    #[test]
    fn rejects_float_negative() {
        assert!(canonical(&json!({"x": -3.14})).is_err());
    }

    #[test]
    fn rejects_float_in_array() {
        assert!(canonical(&json!({"arr": [1.5]})).is_err());
    }

    #[test]
    fn accepts_integer() {
        assert!(canonical(&json!({"x": 42})).is_ok());
    }

    #[test]
    fn accepts_boolean() {
        assert!(canonical(&json!({"x": true})).is_ok());
    }

    #[test]
    fn adversarial_nan_inf() {
        // serde_json cannot directly encode NaN/Inf; we rely on raw JSON parsing.
        let raw = r#{"x": NaN}"#;
        let v: serde_json::Value = serde_json::from_str(raw).expect("valid JSON");
        assert!(canonical(&v).is_err());
    }
}
