# Burn execution exec-e9a0cea63142

- ts: 2026-10-08T20:30:17Z
- lane: nvidia
- task_id: task-c045077d9956
- kind: testgen_rs (round 3)
- objective: generate 6 unit tests for floats_rejected in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 726059fc30d18f4d
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 9538
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-e9a0cea63142"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-e9a0cea63142.txt

## Output excerpt

#[cfg(test)]
mod tests_floats_rejected {
    use super::*;
    use serde_json::json;

    #[test]
    fn rejects_non_integer_floats() {
        assert!(canonical(&json!({"x": 1.5})).is_err());
    }

    #[test]
    fn rejects_negative_floats() {
        assert!(canonical(&json!({"x": -2.3})).is_err());
    }

    #[test]
    fn accepts_integer_valued_floats() {
        assert!(canonical(&json!({"x": 2.0})).is_ok());
    }

    #[test]
    fn rejects_nan() {
        assert!(canonical(&json!({"x": f64::NAN})).is_err());
    }

    #[test]
    fn rejects_infinity() {
        assert!(canonical(&json!({"x": f64::INFINITY})).is_err());
    }

    #[test]
    fn adversarial_malformed_input() {
        let v = json!([1.5, 2.0]);
        assert!(canonical(&v).is_err());
    }
}
