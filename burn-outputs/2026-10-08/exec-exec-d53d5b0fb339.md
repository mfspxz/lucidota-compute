# Burn execution exec-d53d5b0fb339

- ts: 2026-10-08T20:33:38Z
- lane: nvidia
- task_id: task-74695dd61d3a
- kind: testgen_rs (round 4)
- objective: generate 6 unit tests for floats_rejected in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: ec87e0aa49080736
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 16815
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-d53d5b0fb339"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-d53d5b0fb339.txt

## Output excerpt

#[cfg(test)]
mod tests_floats_rejected {
    use super::*;
    use serde_json::json;

    #[test]
    fn int_accepted() {
        assert!(canonical(&json!({"x": 42})).is_ok());
    }

    #[test]
    fn bool_accepted() {
        assert!(canonical(&json!({"flag": true})).is_ok());
    }

    #[test]
    fn string_accepted() {
        assert!(canonical(&json!({"msg": "hello"})).is_ok());
    }

    #[test]
    fn float_rejected() {
        assert!(canonical(&json!({"x": 1.5})).is_err());
    }

    #[test]
    fn nan_rejected() {
        let v = json!({"x": f64::NAN});
        assert!(canonical(&v).is_err());
    }

    #[test]
    fn adversarial_deep_nested_float() {
        let v = json!({
            "level1": {
                "level2": [
                    {"value": 3.14},
                    {"other": "text"}
                ]
            },
            "extra": [1, 2, 3]
        });
        assert!(canonical(&v).is_err());
    }
}
