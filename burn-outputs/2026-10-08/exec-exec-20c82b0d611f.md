# Burn execution exec-20c82b0d611f

- ts: 2026-10-08T20:33:36Z
- lane: nvidia
- task_id: task-3b80f6ea83f6
- kind: testgen_rs (round 4)
- objective: generate 6 unit tests for canonical in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: ffdcb326367d748b
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21731
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-20c82b0d611f"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-20c82b0d611f.txt

## Output excerpt

#[cfg(test)]
mod tests_canonical {
    use super::*;
    use serde_json::json;
    use serde_json::Map;
    use serde_json::Value;

    #[test]
    fn empty_object() {
        let v = json!({});
        assert_eq!(canonical(&v).unwrap(), r#"{}"#);
    }

    #[test]
    fn nested_arrays_and_objects() {
        let v = json!({
            "foo": [1, {"b": 2, "a": 3}],
            "baz": null,
            "qux": false
        });
        assert_eq!(
            canonical(&v).unwrap(),
            r#"{"baz":null,"foo":[1,{"a":3,"b":2}],"qux":false}"#
        );
    }

    #[test]
    fn large_integer_accepted() {
        let big = serde_json::Number::from(12345678901234567890u64);
        let v = json!({"x": big});
        assert!(canonical(&v).is_ok());
        let out = canonical(&v).unwrap();
        assert!(!out.contains('.'));
    }

    #[test]
    fn top_level_must_be_object() {
        let v = json!(42);
        assert!(canonical(&v).is_err());
        let v = json!("string");
        assert!(canonical(&v).is_err());
    }

    #[test]
    fn float_rejected_even_if_integer_like() {
        let v = json!({"x": 1.0});
        assert!(canonical(&v).is_err());
    }

    #[test]
    fn adversarial_deep_nesting_does_not_panic() {
        let mut v = Value::Object(Map::new());
        let mut cur = &mut v;
        for _ in 0..1000 {
            let mut map = Map::new();
            map.insert("next".to_string(), Value::Object(Map::new()));
            *cur = Value::Object(map);
            if let Value::Object(ref mut m) = cur {
                cur = m.get_mut("next").unwrap();
            }
        }
        let outcome = std::panic::catch_unwind(|| canonical(&v));
        assert!(outcome.is_ok(), "canonical panicked on deep nesting");
        let _ = outcome.unwrap();
    }
}
