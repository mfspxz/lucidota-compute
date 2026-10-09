# Burn execution exec-3d5713dd7b3e

- ts: 2026-10-08T20:20:30Z
- lane: nvidia
- task_id: task-7bda0f79ae11
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for canonical in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: b63b6779aaa2d67d
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 9229
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-3d5713dd7b3e"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-3d5713dd7b3e.txt

## Output excerpt

#[cfg(test)]
mod tests_canonical {
    use super::*;
    use serde_json::json;

    #[test]
    fn empty_object() {
        let v = json!({});
        assert_eq!(canonical(&v).unwrap(), r#"{}"#);
    }

    #[test]
    fn nested_arrays_and_objects() {
        let v = json!({
            "c": [{"b": 2, "a": 1}, null, false],
            "a": {"z": 26, "m": {"x": 24, "y": 25}}
        });
        assert_eq!(
            canonical(&v).unwrap(),
            r#"{"a":{"m":{"x":24,"y":25},"z":26},"c":[{"a":1,"b":2},null,false]}"#
        );
    }

    #[test]
    fn unicode_and_escaped_strings() {
        let v = json!({
            "😀": "café",
            "tab": "a\tb",
            "quote": "He said \"Hello\"",
            "back": "path\\to\\file"
        });
        let expected = r#"{"😀":"café","back":"path\\to\\file","quote":"He said \"Hello\"","tab":"a\tb"}"#;
        assert_eq!(canonical(&v).unwrap(), expected);
    }

    #[test]
    fn top_level_must_be_object() {
        let v = json!(42);
        assert!(canonical(&v).is_err());
        let v = json!("string");
        assert!(canonical(&v).is_err());
        let v = json!(true);
        assert!(canonical(&v).is_err());
    }

    #[test]
    fn float_rejected_anywhere() {
        // top-level float
        assert!(canonical(&json!({ "x": 1.5 })).is_err());
        // float inside array
        assert!(canonical(&json!({ "arr": [1, 2.0, 3] })).is_err());
        // float nested deep
        let v = json!({
            "a": {
                "b": {
                    "c": 0.0
                }
            }
        });
        assert!(canonical(&v).is_err());
    }

    #[test]
    fn adversarial_deep_nesting_does_not_panic() {
        // Build a deeply nested object (depth 1000) – should still return Ok
        let mut v = json!({});
        let mut cur = &mut v;
        for _ in 0..1000 {
            if let serde_json::Value::Object(map) = cur {
                map.insert("next".to_string(), json!({}));
                if let serde_json::Value::Object(next) = map.get_mut("next").unwrap() {
                    cur = next;
                } else {
                    panic!("unexpected type");
                }
            } else {
                panic!("expected object");
            }
        }
        assert!(canonical(&v).is_ok());
    }
}
