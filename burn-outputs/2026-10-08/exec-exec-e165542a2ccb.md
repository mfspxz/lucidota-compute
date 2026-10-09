# Burn execution exec-e165542a2ccb

- ts: 2026-10-08T20:27:03Z
- lane: nvidia
- task_id: task-7bd74a487894
- kind: testgen_rs (round 2)
- objective: generate 6 unit tests for canonical in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 61f14442f49de871
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15818
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-e165542a2ccb"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-e165542a2ccb.txt

## Output excerpt

#[cfg(test)]
mod tests_canonical {
    use super::*;
    use serde_json::{json, Map, Value};

    #[test]
    fn empty_object() {
        let v = json!({});
        assert_eq!(canonical(&v).unwrap(), r#"{}"#);
    }

    #[test]
    fn nested_arrays_and_objects() {
        let v = json!({
            "c": [{"b": 2, "a": 1}],
            "a": {"z": 9, "m": {"x": 0}}
        });
        assert_eq!(
            canonical(&v).unwrap(),
            r#"{"a":{"m":{"x":0},"z":9},"c":[{"a":1,"b":2}]}"#
        );
    }

    #[test]
    fn boundary_integer_limits() {
        let v = json!({
            "max": std::i64::MAX,
            "min": std::i64::MIN,
            "zero": 0i64
        });
        let hash1 = hash_record(&v).expect("canonicalization should succeed");
        let hash2 = hash_record(&v).expect("canonicalization should succeed");
        assert_eq!(hash1, hash2);
    }

    #[test]
    fn error_top_level_not_object() {
        for v in &[json!([]), json!(42), json!("hello"), json!(true), json!(null)] {
            assert!(canonical(v).is_err(), "unexpected ok for {:?}", v);
        }
    }

    #[test]
    fn error_float_anywhere() {
        let v = json!({"a": {"b": 3.14}});
        assert!(canonical(&v).is_err());
        let v2 = json!([1.0, 2]);
        assert!(canonical(&v2).is_err());
    }

    #[test]
    fn adversarial_deep_nesting_stack_safety() {
        fn make_deep(depth: usize) -> Value {
            if depth == 0 {
                json!({})
            } else {
                let mut m = Map::new();
                m.insert("k".to_string(), make_deep(depth - 1));
                Value::Object(m)
            }
        }
        let v = make_deep(1000);
        let hash = hash_record(&v).expect("deep nesting should canonicalize");
        assert_eq!(hash, hash_record(&v).expect("hash should be stable"));
    }
}
