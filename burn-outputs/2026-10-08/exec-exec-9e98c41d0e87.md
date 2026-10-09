# Burn execution exec-9e98c41d0e87

- ts: 2026-10-08T20:30:26Z
- lane: nvidia
- task_id: task-0d3892dc74c1
- kind: testgen_rs (round 3)
- objective: generate 6 unit tests for hash_record in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 2a28927d5cccb052
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21496
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-9e98c41d0e87"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-9e98c41d0e87.txt

## Output excerpt

#[cfg(test)]
mod tests_hash_record {
    use super::*;
    use serde_json::json;

    #[test]
    fn hash_record_simple_object() {
        let v = json!({"a": 1, "b": 2});
        let h1 = hash_record(&v).expect("hash succeeded");
        let h2 = hash_record(&v).expect("hash succeeded");
        assert_eq!(h1, h2);
        let v2 = json!({"b": 2, "a": 1});
        assert_eq!(hash_record(&v).unwrap(), hash_record(&v2).unwrap());
    }

    #[test]
    fn hash_record_nested_object() {
        let v = json!({
            "outer": {
                "inner": {
                    "z": 26,
                    "a": 1
                },
                "mid": 5
            },
            "single": null
        });
        let h = hash_record(&v).expect("hash succeeded");
        assert_eq!(h, hash_record(&v).unwrap());
    }

    #[test]
    fn hash_record_array_and_primitives() {
        let v = json!({
            "numbers": [1, 2, 3],
            "text": "hello",
            "flag": true,
            "empty": {}
        });
        let h = hash_record(&v).expect("hash succeeded");
        assert_eq!(h, hash_record(&v).unwrap());
    }

    #[test]
    fn hash_record_error_float() {
        let v = json!({"x": 1.5});
        assert!(hash_record(&v).is_err());
    }

    #[test]
    fn hash_record_error_nested_float() {
        let v = json!({"outer": {"inner": 3.14}});
        assert!(hash_record(&v).is_err());
    }

    #[test]
    fn hash_record_adversarial_deep_nesting() {
        let mut v = json!({});
        for _ in 0..100 {
            v = json!({"level": v});
        }
        let h = hash_record(&v).expect("hash succeeded for deep nesting");
        assert_eq!(h, hash_record(&v).unwrap());
    }
}
