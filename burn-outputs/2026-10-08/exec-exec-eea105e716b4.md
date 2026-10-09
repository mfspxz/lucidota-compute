# Burn execution exec-eea105e716b4

- ts: 2026-10-08T20:52:59Z
- lane: nvidia
- task_id: task-8782b4523258
- kind: testgen_rs (round 10)
- objective: generate 6 unit tests for canonical_value in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 65e3fccd63c08028
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18243
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-eea105e716b4"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-eea105e716b4.txt

## Output excerpt

#[cfg(test)]
mod tests_canonical_value {
    use super::*;
    use serde_json::{json, Value, Map};

    #[test]
    fn object_keys_sorted_recursively() {
        let v = json!({"z": 1, "a": {"y": 2, "b": 3}});
        let expected = json!({"a": {"b": 3, "y": 2}, "z": 1});
        assert_eq!(canonical_value(&v).unwrap(), expected);
    }

    #[test]
    fn array_order_preserved() {
        let v = json!([{"b": 2, "a": 1}, {"d": 4, "c": 3}]);
        let expected = json!([{"a": 1, "b": 2}, {"c": 3, "d": 4}]);
        assert_eq!(canonical_value(&v).unwrap(), expected);
    }

    #[test]
    fn integer_numbers_pass_through() {
        let v = json!({"x": 42, "y": -7});
        assert_eq!(canonical_value(&v).unwrap(), v);
    }

    #[test]
    fn float_numbers_rejected() {
        let v = json!({"x": 1.5});
        assert!(canonical_value(&v).is_err());
    }

    #[test]
    fn nested_float_error_propagates() {
        let v = json!({"top": {"mid": 3.14}});
        assert!(canonical_value(&v).is_err());
    }

    #[test]
    fn adversarial_large_map_handled_without_panic() {
        let mut map = Map::new();
        for i in (0..10_000).rev() {
            let key = format!("k{:05}", i);
            map.insert(key, json!(i));
        }
        let v = Value::Object(map);
        let result = canonical_value(&v).expect("should succeed");
        if let Value::Object(sorted) = &result {
            let keys: Vec<String> = sorted.keys().cloned().collect();
            let expected: Vec<String> = (0..10_000).map(|i| format!("k{:05}", i)).collect();
            assert_eq!(keys, expected);
        } else {
            panic!("expected object");
        }
    }
}
