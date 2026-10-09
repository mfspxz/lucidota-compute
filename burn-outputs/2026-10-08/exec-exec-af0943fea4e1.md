# Burn execution exec-af0943fea4e1

- ts: 2026-10-08T20:13:01Z
- lane: nvidia
- task_id: task-0470d864a3b0
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for floats_rejected in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: c7002d8ffcac3555
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 13433
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-af0943fea4e1"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-af0943fea4e1.txt

## Output excerpt

#[cfg(test)]
mod tests_floats_rejected {
    use super::*;
    use serde_json::json;

    #[test]
    fn integer_accepted() {
        assert!(canonical(&json!({"x": 42})).is_ok());
    }

    #[test]
    fn large_integer_accepted() {
        assert!(canonical(&json!({"x": 9_007_199_254_740_991})).is_ok());
    }

    #[test]
    fn boolean_accepted() {
        assert!(canonical(&json!({"flag": true})).is_ok());
        assert!(canonical(&json!({"flag": false})).is_ok());
    }

    #[test]
    fn floats_rejected_basic() {
        assert!(canonical(&json!({"x": 1.5})).is_err());
    }

    #[test]
    fn float_with_fraction_rejected() {
        assert!(canonical(&json!({"x": 3.14})).is_err());
    }

    #[test]
    fn hostile_nested_object_with_float() {
        let v = json!({
            "user": {
                "score": 2.5,
                "active": true
            },
            "tags": ["a", "b"]
        });
        assert!(canonical(&v).is_err());
    }
}
