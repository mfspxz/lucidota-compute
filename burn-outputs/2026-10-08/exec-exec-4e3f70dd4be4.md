# Burn execution exec-4e3f70dd4be4

- ts: 2026-10-08T21:08:07Z
- lane: nvidia
- task_id: task-b2cf7e946e83
- kind: testgen_rs (round 15)
- objective: generate 6 unit tests for floats_rejected in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 997421020b225378
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14322
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-4e3f70dd4be4"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-4e3f70dd4be4.txt

## Output excerpt

#[cfg(test)]
mod tests_floats_rejected {
    use super::*;
    use serde_json::json;

    #[test]
    fn floats_rejected_happy_integers() {
        assert!(canonical(&json!({"x": 42})).is_ok());
    }

    #[test]
    fn floats_rejected_happy_mixed() {
        assert!(canonical(&json!({"a": 1, "b": "text", "c": true, "d": null, "e": [1, 2, 3]})).is_ok());
    }

    #[test]
    fn floats_rejected_boundary_integral_float() {
        // 2.0 is still a f64, should be rejected
        assert!(canonical(&json!({"x": 2.0})).is_err());
    }

    #[test]
    fn floats_rejected_error_nested_float() {
        assert!(canonical(&json!({"outer": {"inner": 3.14}})).is_err());
    }

    #[test]
    fn floats_rejected_error_array_contains_float() {
        assert!(canonical(&json!({"arr": [1, 2.5, 3]})).is_err());
    }

    #[test]
    fn floats_rejected_adversarial_deep_nesting() {
        // Build a deep nested object with a float at depth 100
        let mut v = json!({});
        let mut cur = &mut v;
        for _ in 0..100 {
            cur.as_object_mut().unwrap().insert("next".to_string(), json!({}));
            cur = cur.as_object_mut().unwrap().get_mut("next").unwrap();
        }
        cur.as_object_mut().unwrap().insert("float".to_string(), json!(1.5));
        assert!(canonical(&v).is_err());
    }
}
