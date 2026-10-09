# Burn execution exec-ee344aed88f3

- ts: 2026-10-08T20:30:33Z
- lane: nvidia
- task_id: task-9a8b46d5711f
- kind: testgen_rs (round 3)
- objective: generate 6 unit tests for hash_stable in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: a783cd03c2e20415
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 24249
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-ee344aed88f3"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-ee344aed88f3.txt

## Output excerpt

#[cfg(test)]
mod tests_hash_stable {
    use super::hash_record;
    use serde_json::{json, Value};

    #[test]
    fn test_hash_stable_same_object() {
        let v = json!({"b": 2, "a": 1});
        let h1 = hash_record(&v).expect("hash failed");
        let h2 = hash_record(&v).expect("hash failed");
        assert_eq!(h1, h2);
    }

    #[test]
    fn test_hash_stable_order_invariant() {
        let v1 = json!({"x": 1, "y": 2});
        let v2 = json!({"y": 2, "x": 1});
        assert_eq!(
            hash_record(&v1).expect("hash failed"),
            hash_record(&v2).expect("hash failed")
        );
    }

    #[test]
    fn test_hash_stable_empty_and_nested() {
        let empty = json!({});
        let nested = json!({"a": {}, "b": []});

        let h_empty1 = hash_record(&empty).expect("hash failed");
        let h_empty2 = hash_record(&empty).expect("hash failed");
        assert_eq!(h_empty1, h_empty2);

        let h_nested1 = hash_record(&nested).expect("hash failed");
        let h_nested2 = hash_record(&nested).expect("hash failed");
        assert_eq!(h_nested1, h_nested2);
    }

    #[test]
    fn test_hash_record_err_on_non_object() {
        let v = json!(42);
        assert!(hash_record(&v).is_err());
    }

    #[test]
    fn test_hash_record_err_on_array() {
        let v = json!([1, 2, 3]);
        assert!(hash_record(&v).is_err());
    }

    #[test]
    fn test_hash_record_adversarial_deep_nesting() {
        // Build a deeply nested object (depth 1000)
        let mut v = json!({});
        let mut cur = &mut v;
        for _ in 0..1000 {
            if let Value::Object(map) = cur {
                map.insert("next".to_string(), json!({}));
                if let Some(Value::Object(next_map)) = map.get_mut("next") {
                    cur = next_map;
                } else {
                    break;
                }
            } else {
                break;
            }
        }
        // Ensure the function does not panic; accept Ok or Err.
        match hash_record(&v) {
            Ok(_) => {}
            Err(e) => {
                // Error should be informative, not empty.
                assert!(!e.is_empty(), "error message should not be empty");
            }
        }
    }
}
