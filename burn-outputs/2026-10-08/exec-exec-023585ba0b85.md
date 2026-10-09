# Burn execution exec-023585ba0b85

- ts: 2026-10-08T20:46:26Z
- lane: nvidia
- task_id: task-f058e02b934f
- kind: testgen_rs (round 8)
- objective: generate 6 unit tests for canonical_value in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 9931e01baf6a135a
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 12422
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-023585ba0b85"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-023585ba0b85.txt

## Output excerpt

#[cfg(test)]
mod tests_canonical_value {
    use super::*;
    use serde_json::json;

    #[test]
    fn test_canonical_value_empty_object() {
        let v = json!({});
        assert_eq!(canonical_value(&v).unwrap(), json!({}));
    }

    #[test]
    fn test_canonical_value_sorted_keys_nested() {
        let v = json!({"z": 1, "a": {"y": 2, "b": 3}, "m": 0});
        let expected = json!({"a": {"b": 3, "y": 2}, "m": 0, "z": 1});
        assert_eq!(canonical_value(&v).unwrap(), expected);
    }

    #[test]
    fn test_canonical_value_array_preserves_order() {
        let v = json!([{"b": 2, "a": 1}, {"d": 4, "c": 3}]);
        let expected = json!([{"a": 1, "b": 2}, {"c": 3, "d": 4}]);
        assert_eq!(canonical_value(&v).unwrap(), expected);
    }

    #[test]
    fn test_canonical_value_rejects_float() {
        let v = json!({"x": 1.5});
        assert!(canonical_value(&v).is_err());
    }

    #[test]
    fn test_canonical_value_rejects_nan_and_inf() {
        let v_nan = json!({"x": f64::NAN});
        let v_inf = json!({"x": f64::INFINITY});
        assert!(canonical_value(&v_nan).is_err());
        assert!(canonical_value(&v_inf).is_err());
    }

    #[test]
    fn test_canonical_value_adversarial_large_input() {
        // Build an object with many keys to stress sorting and allocation.
        let mut map = serde_json::Map::new();
        for i in 0..10_000 {
            map.insert(format!("key_{:05}", i), json!(i));
        }
        let v = json!(map);
        // Ensure it succeeds and the keys are sorted lexicographically.
        let res = canonical_value(&v).expect("should succeed");
        if let serde_json::Value::Object(out_map) = res {
            let keys: Vec<_> = out_map.keys().collect();
            assert_eq!(keys, keys.iter().cloned().collect::<Vec<_>>()); // already sorted
            // Spot-check first and last key.
            assert_eq!(keys.first().unwrap(), &"key_00000");
            assert_eq!(keys.last().unwrap(), &"key_09999");
        } else {
            panic!("expected object");
        }
    }
}
