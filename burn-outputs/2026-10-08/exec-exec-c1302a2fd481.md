# Burn execution exec-c1302a2fd481

- ts: 2026-10-08T20:23:53Z
- lane: nvidia
- task_id: task-ab7e8dfae040
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for floats_rejected in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 0c151eec4acad259
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 12215
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-c1302a2fd481"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-c1302a2fd481.txt

## Output excerpt

#[cfg(test)]
mod tests_floats_rejected {
    use super::*;
    use serde_json::json;

    #[test]
    fn ints_accepted() {
        assert!(canonical(&json!({"x": 42})).is_ok());
    }

    #[test]
    fn zero_and_negative_int() {
        assert!(canonical(&json!({"x": 0})).is_ok());
        assert!(canonical(&json!({"x": -7})).is_ok());
    }

    #[test]
    fn large_int_boundary() {
        assert!(canonical(&json!({"x": i64::MAX})).is_ok());
        assert!(canonical(&json!({"x": i64::MIN})).is_ok());
    }

    #[test]
    fn float_rejected() {
        assert!(canonical(&json!({"x": 1.5})).is_err());
    }

    #[test]
    fn float_decimal_rejected() {
        assert!(canonical(&json!({"x": 0.1})).is_err());
        assert!(canonical(&json!({"x": 3.141592653589793})).is_err());
    }

    #[test]
    fn adversarial_nested_float() {
        let v = json!({
            "a": {
                "b": {
                    "c": [0, 1, {"d": 2.5}]
                }
            }
        });
        assert!(canonical(&v).is_err());
    }
}
