# Burn execution exec-1d38d9431e10

- ts: 2026-10-08T20:25:45Z
- lane: nvidia
- task_id: task-3165b238efb3
- kind: testgen_rs (round 2)
- objective: generate 6 unit tests for canonical_value in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 919c17fa72edb682
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14296
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-1d38d9431e10"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-1d38d9431e10.txt

## Output excerpt

#[cfg(test)]
mod tests_canonical_value {
    use super::*;
    use serde_json::json;

    #[test]
    fn empty_object() {
        let v = json!({});
        assert_eq!(canonical_value(&v).unwrap(), json!({}));
    }

    #[test]
    fn nested_array_and_object() {
        let v = json!({"a": [{"z": 1, "a": 2}], "b": {}});
        let expected = json!({"a": [{"a": 2, "z": 1}], "b": {}});
        assert_eq!(canonical_value(&v).unwrap(), expected);
    }

    #[test]
    fn large_integer_preserved() {
        let big = 12345678901234567890u64;
        let v = json!(big);
        assert_eq!(canonical_value(&v).unwrap(), json!(big));
    }

    #[test]
    fn float_rejected() {
        assert!(canonical_value(&json!(3.14)).is_err());
    }

    #[test]
    fn nan_inf_rejected() {
        assert!(canonical_value(&json!(std::f64::NAN)).is_err());
        assert!(canonical_value(&json!(std::f64::INFINITY)).is_err());
    }

    #[test]
    fn adversarial_deep_nesting() {
        let mut v = json!({});
        let mut cur = &mut v;
        for _ in 0..100 {
            if let serde_json::Value::Object(map) = cur {
                let new_obj = serde_json::json!({});
                map.insert("next".to_string(), new_obj);
                if let serde_json::Value::Object(next_map) = map.get_mut("next").unwrap() {
                    cur = next_map;
                } else {
                    panic!("unexpected");
                }
            } else {
                panic!("expected object");
            }
        }
        assert!(canonical_value(&v).is_ok());
    }
}
