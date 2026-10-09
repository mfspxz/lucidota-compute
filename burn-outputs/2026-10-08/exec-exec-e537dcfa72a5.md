# Burn execution exec-e537dcfa72a5

- ts: 2026-10-08T21:18:03Z
- lane: nvidia
- task_id: task-5af491e1520e
- kind: testgen_rs (round 18)
- objective: generate 6 unit tests for floats_rejected in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 906a90225def8d1f
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=no, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19956
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-e537dcfa72a5"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-e537dcfa72a5.txt

## Output excerpt

#[cfg(test)]
mod tests_floats_rejected {
    use super::canonical;

    #[test]
    fn object_without_floats_accepted() {
        assert!(canonical(&json!({"a":1,"b":-2,"c":0})).is_ok());
    }

    #[test]
    fn array_without_floats_accepted() {
        assert!(canonical(&json!([1,2,3])).is_ok());
    }

    #[test]
    fn max_safe_integer_accepted() {
        assert!(canonical(&json!({"x":9_007_199_254_740_991})).is_ok());
    }

    #[test]
    fn simple_float_rejected() {
        assert!(canonical(&json!({"x":1.5})).is_err());
        assert!(canonical(&json!({"y":-0.0})).is_err());
        assert!(canonical(&json!({"z":2.0})).is_err());
    }

    #[test]
    fn nested_float_rejected() {
        assert!(canonical(&json!({"outer":{"inner":3.14}})).is_err());
        assert!(canonical(&json!({"a":[1,2.0,3]})).is_err());
    }

    #[test]
    fn adversarial_deeply_nested_mixed() {
        let v = json!({
            "level1": {
                "level2": {
                    "level3": {
                        "data": [0,1,2,3,4.5,6]
                    }
                }
            }
        });
        assert!(canonical(&v).is_err());
    }
}
