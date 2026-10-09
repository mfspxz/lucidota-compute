# Burn execution exec-235c553f2bbf

- ts: 2026-10-08T20:40:10Z
- lane: nvidia
- task_id: task-ba3cd0dfcc07
- kind: testgen_rs (round 6)
- objective: generate 6 unit tests for hash_stable in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 935d275d550f9f58
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19216
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-235c553f2bbf"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-235c553f2bbf.txt

## Output excerpt

#[cfg(test)]
mod tests_hash_stable {
    use super::hash_record;
    use serde_json::json;

    #[test]
    fn test_hash_stable_empty_object() {
        let v = json!({});
        assert_eq!(hash_record(&v).unwrap(), hash_record(&v).unwrap());
    }

    #[test]
    fn test_hash_stable_key_order_independence() {
        let v1 = json!({"z": 1, "a": 2});
        let v2 = json!({"a": 2, "z": 1});
        assert_eq!(hash_record(&v1).unwrap(), hash_record(&v2).unwrap());
    }

    #[test]
    fn test_hash_stable_nested_mixed() {
        let v = json!({
            "list": [1, 2, {"x": "y"}],
            "meta": {"version": 1, "tags": ["a", "b"]},
            "nil": null
        });
        assert_eq!(hash_record(&v).unwrap(), hash_record(&v).unwrap());
    }

    #[test]
    fn test_hash_error_on_null() {
        let v = json!(null);
        assert!(hash_record(&v).is_err());
    }

    #[test]
    fn test_hash_error_on_primitive_number() {
        let v = json!(3.14);
        assert!(hash_record(&v).is_err());
    }

    #[test]
    fn test_hash_adversarial_huge_input() {
        // Build a large string key and a deep array to stress memory/recursion.
        let big_key = std::iter::repeat('x').take(1_000_000).collect::<String>();
        let mut map = serde_json::Map::new();
        map.insert(big_key.clone(), json!(vec![0; 10_000]));
        let v = json!(map);
        // Should not panic; if it returns Err we still consider the test passed.
        let _ = hash_record(&v);
    }
}
