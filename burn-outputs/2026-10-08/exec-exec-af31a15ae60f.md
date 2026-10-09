# Burn execution exec-af31a15ae60f

- ts: 2026-10-08T21:06:25Z
- lane: nvidia
- task_id: task-c338e2764d73
- kind: testgen_rs (round 14)
- objective: generate 6 unit tests for hash_stable in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: f0de6a59bf84da62
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 28504
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-af31a15ae60f"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-af31a15ae60f.txt

## Output excerpt

#[cfg(test)]
mod tests_hash_stable {
    use super::hash_record;
    use serde_json::{Map, Value};
    use std::panic::catch_unwind;

    // Happy-path / boundary tests
    #[test]
    fn test_empty_object_is_deterministic() {
        // Deterministic CI check: idempotence of hash on same input
        let v = json!({});
        let h1 = hash_record(&v).expect("hashing empty object should succeed");
        let h2 = hash_record(&v).expect("hashing empty object should succeed");
        assert_eq!(h1, h2);
    }

    #[test]
    fn test_key_order_does_not_affect_hash() {
        // Deterministic CI check: commutative property w.r.t. key order
        let v1 = json!({"a": 1, "b": 2});
        let v2 = json!({"b": 2, "a": 1});
        let h1 = hash_record(&v1).expect("hashing object should succeed");
        let h2 = hash_record(&v2).expect("hashing object should succeed");
        assert_eq!(h1, h2);
    }

    #[test]
    fn test_nested_structure_is_stable() {
        // Deterministic CI check: stability across deep nesting
        let v = json!({
            "level1": {
                "level2": [null, true, 42, {"x": "y"}]
            },
            "z": ""
        });
        let h1 = hash_record(&v).expect("hashing nested object should succeed");
        let h2 = hash_record(&v).expect("hashing nested object should succeed");
        assert_eq!(h1, h2);
    }

    // Error-path tests
    #[test]
    fn test_non_object_value_results_in_error() {
        // Deterministic CI check: non‑object JSON yields Err
        let v = json!(3.14);
        assert!(hash_record(&v).is_err(), "expected error for number input");
    }

    #[test]
    fn test_array_value_results_in_error() {
        // Deterministic CI check: array JSON yields Err
        let v = json!([1, "two", false]);
        assert!(hash_record(&v).is_err(), "expected error for array input");
    }

    // Adversarial test (malformed input / hostile caller)
    #[test]
    fn test_large_input_does_not_panic() {
        // Deterministic CI check: function must not panic on huge inputs
        let mut map = Map::new();
        for i in 0..100_000 {
            map.insert(i.to_string(), json!(i));
        }
        let v = Value::Object(map);
        let outcome = catch_unwind(|| hash_record(&v));
        assert!(outcome.is_ok(), "hash_record panicked on large input");
        // Regardless of Ok/Err, we only require no panic
    }
}
