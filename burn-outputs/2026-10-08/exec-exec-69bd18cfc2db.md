# Burn execution exec-69bd18cfc2db

- ts: 2026-10-08T20:11:45Z
- lane: nvidia
- task_id: task-f7a8a578b6d3
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for floats_rejected in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 5d3d93ed25f56e47
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15740
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-69bd18cfc2db"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-69bd18cfc2db.txt

## Output excerpt

#[cfg(test)]
mod tests_floats_rejected {
    use super::*;
    use serde_json::json;

    #[test]
    fn test_int_accepted() {
        assert!(canonical(&json!({"x": 42})).is_ok());
    }

    #[test]
    fn test_bool_accepted() {
        assert!(canonical(&json!({"flag": true})).is_ok());
    }

    #[test]
    fn test_string_accepted() {
        assert!(canonical(&json!({"msg": "hello"})).is_ok());
    }

    #[test]
    fn test_nan_rejected() {
        let mut v = json!({"x": 0.0});
        v["x"] = serde_json::Value::from(f64::NAN);
        assert!(canonical(&v).is_err());
    }

    #[test]
    fn test_inf_rejected() {
        let mut v = json!({"x": 0.0});
        v["x"] = serde_json::Value::from(f64::INFINITY);
        assert!(canonical(&v).is_err());
    }

    #[test]
    fn test_adversarial_nested_nan() {
        let mut v = json!({"data": []});
        let nan_val = serde_json::Value::from(f64::NAN);
        v["data"] = serde_json::Value::Array(vec![nan_val]);
        assert!(canonical(&v).is_err());
    }
}
