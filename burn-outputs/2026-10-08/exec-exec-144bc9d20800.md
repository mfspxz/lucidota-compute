# Burn execution exec-144bc9d20800

- ts: 2026-10-08T20:43:14Z
- lane: nvidia
- task_id: task-670d8e70f091
- kind: testgen_rs (round 7)
- objective: generate 6 unit tests for floats_rejected in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 858fda1a7dc81450
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 9915
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-144bc9d20800"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-144bc9d20800.txt

## Output excerpt

#[cfg(test)]
mod tests_floats_rejected {
    use super::*;
    use serde_json::json;

    #[test]
    fn rejects_simple_float() {
        assert!(canonical(&json!({"x": 1.5})).is_err());
    }

    #[test]
    fn rejects_negative_float() {
        assert!(canonical(&json!({"x": -2.3})).is_err());
    }

    #[test]
    fn rejects_zero_float() {
        assert!(canonical(&json!({"x": 0.0})).is_err());
    }

    #[test]
    fn accepts_integer() {
        assert!(canonical(&json!({"x": 42})).is_ok());
    }

    #[test]
    fn accepts_bool_and_string() {
        let v = json!({"flag": true, "msg": "hello"});
        assert!(canonical(&v).is_ok());
    }

    #[test]
    fn adversarial_nan_inf() {
        let v = json!({"x": f64::NAN});
        assert!(canonical(&v).is_err());
        let v2 = json!({"x": f64::INFINITY});
        assert!(canonical(&v2).is_err());
    }
}
