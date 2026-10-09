# Burn execution exec-24bc53e841e8

- ts: 2026-10-08T20:38:41Z
- lane: nvidia
- task_id: task-9064ec7c0fd4
- kind: testgen_rs (round 6)
- objective: generate 6 unit tests for canonical_value in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: de2baa54c673c438
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14394
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-24bc53e841e8"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-24bc53e841e8.txt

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
    fn nested_mixed_types() {
        let v = json!({
            "arr": [1, true, null, "hello", {"x": 5}],
            "obj": {"b": 2, "a": 1}
        });
        let expected = json!({
            "arr": [1, true, null, "hello", {"x": 5}],
            "obj": {"a": 1, "b": 2}
        });
        assert_eq!(canonical_value(&v).unwrap(), expected);
    }

    #[test]
    fn large_integer_preserved() {
        let big = i64::MAX;
        let v = json!({ "big": big });
        assert_eq!(canonical_value(&v).unwrap(), json!({ "big": big }));
    }

    #[test]
    fn float_in_object_rejected() {
        let v = json!({ "a": { "x": 3.14 } });
        assert!(canonical_value(&v).is_err());
    }

    #[test]
    fn float_in_array_rejected() {
        let v = json!({ "nums": [1, 2.0, 3] });
        assert!(canonical_value(&v).is_err());
    }

    #[test]
    fn adversarial_deep_nesting_does_not_panic() {
        let mut v = json!({});
        let mut cur = &mut v;
        for _ in 0..1000 {
            if let Value::Object(map) = cur {
                map.insert("a".to_string(), json!({}));
                if let Some(Value::Object(inner)) = map.get_mut("a") {
                    cur = inner;
                } else {
                    panic!("unexpected");
                }
            } else {
                panic!("expected object");
            }
        }
        let res = canonical_value(&v);
        assert!(res.is_ok());
        if let Value::Object(root) = &v {
            assert_eq!(root.len(), 1);
            assert!(root.contains_key("a"));
        }
    }
}
