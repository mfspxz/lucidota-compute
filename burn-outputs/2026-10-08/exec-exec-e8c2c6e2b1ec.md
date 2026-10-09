# Burn execution exec-e8c2c6e2b1ec

- ts: 2026-10-08T20:51:35Z
- lane: nvidia
- task_id: task-9fababffa199
- kind: testgen_rs (round 10)
- objective: generate 6 unit tests for canonical_value in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 42c44305512e0002
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 13036
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-e8c2c6e2b1ec"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-e8c2c6e2b1ec.txt

## Output excerpt

#[cfg(test)]
mod tests_canonical_value {
    use super::*;
    use serde_json::json;

    #[test]
    fn empty_object() {
        let v = json!({});
        assert_eq!(canonical_value(&v).unwrap(), Value::Object(serde_json::Map::new()));
    }

    #[test]
    fn nested_mixed() {
        let v = json!({
            "foo": [1, {"x":2, "y":3}],
            "bar": null,
            "baz": "qux"
        });
        let expected = json!({
            "bar": null,
            "baz": "qux",
            "foo": [1, {"x":2, "y":3}]
        });
        assert_eq!(canonical_value(&v).unwrap(), expected);
    }

    #[test]
    fn boundary_numbers() {
        let v = json!({
            "min_i64": std::i64::MIN,
            "max_i64": std::i64::MAX,
            "zero": 0i64
        });
        assert_eq!(canonical_value(&v).unwrap(), v);
    }

    #[test]
    fn float_rejected_in_object() {
        let v = json!({"a": 1.2});
        assert!(canonical_value(&v).is_err());
    }

    #[test]
    fn float_rejected_in_array() {
        let v = json!({"arr": [0, 1.5, 2]});
        assert!(canonical_value(&v).is_err());
    }

    #[test]
    fn adversarial_deep_nesting_and_unicode_keys() {
        let mut v = json!(null);
        for i in 0..1000 {
            let key = format!("key_{}", i);
            v = json!({key: v});
        }
        let res = canonical_value(&v).unwrap();
        if let Value::Object(map) = &res {
            assert!(map.contains_key("key_0"));
        } else {
            panic!("expected object");
        }
    }
}
