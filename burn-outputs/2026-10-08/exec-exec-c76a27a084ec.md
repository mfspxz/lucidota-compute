# Burn execution exec-c76a27a084ec

- ts: 2026-10-08T20:48:18Z
- lane: nvidia
- task_id: task-299491e0e378
- kind: testgen_rs (round 9)
- objective: generate 6 unit tests for canonical_value in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 007f02567bc55c90
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 10168
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-c76a27a084ec"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-c76a27a084ec.txt

## Output excerpt

#[cfg(test)]
mod tests_canonical_value {
    use super::*;
    use serde_json::json;

    #[test]
    fn test_object_sorted_keys() {
        let v = json!({"c": 3, "a": {"z": 1, "m": 2}, "b": []});
        let expected = r#"{"a":{"m":2,"z":1},"b":[],"c":3}"#;
        assert_eq!(canonical_value(&v).unwrap(), json!(expected));
    }

    #[test]
    fn test_array_preserves_element_order() {
        let v = json!([{"x": 9, "a": 1}, 42, null, true, "text"]);
        let expected = r#"[{"a":1,"x":9},42,null,true,"text"]"#;
        assert_eq!(canonical_value(&v).unwrap(), json!(expected));
    }

    #[test]
    fn test_integer_number_passthrough() {
        for n in &[0i64, 1, -1, i64::MAX, i64::MIN, u64::MAX as i128] {
            let v = json!(n);
            assert_eq!(canonical_value(&v).unwrap(), v);
        }
    }

    #[test]
    fn test_primitive_types_passthrough() {
        let cases = [
            json!(true),
            json!(false),
            json!("hello"),
            json!(null),
        ];
        for v in cases {
            assert_eq!(canonical_value(&v).unwrap(), v);
        }
    }

    #[test]
    fn test_float_and_nan_rejected() {
        let bad = [
            json!(1.5),
            json!(0.0),
            json!(-2.5),
            json!(std::f64::NAN),
            json!(std::f64::INFINITY),
            json!(std::f64::NEG_INFINITY),
        ];
        for v in bad {
            assert!(canonical_value(&v).is_err(), "value {:?} should be rejected", v);
        }
    }

    #[test]
    fn test_adversarial_deep_nesting() {
        // Build a deeply nested object (depth 1000) to ensure no stack overflow.
        let mut v = json!(0);
        for _ in 0..1000 {
            v = json!({"level": v});
        }
        // The canonicalization should succeed and produce a sorted (single-key) structure.
        let res = canonical_value(&v).expect("deep nesting should not panic");
        // Verify that the outermost object still has exactly one key "level".
        if let Value::Object(map) = &res {
            assert_eq!(map.len(), 1);
            assert!(map.contains_key("level"));
        } else {
            panic!("expected object");
        }
    }
}
