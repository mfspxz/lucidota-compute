# Burn execution exec-a095804ae8c7

- ts: 2026-10-08T20:39:54Z
- lane: nvidia
- task_id: task-70a5881e4544
- kind: testgen_rs (round 6)
- objective: generate 6 unit tests for canonical in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 24c1fd88b4460811
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 11168
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-a095804ae8c7"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-a095804ae8c7.txt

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
            "arr": [{"z": 1, "a": 2}, [3, {"b": 4}]],
            "obj": {"x": {"y": [5]}}
        });
        let expected = r#"{"arr":[{"a":2,"z":1},[3,{"b":4}]],"obj":{"x":{"y":[5]}}}"#;
        assert_eq!(canonical(&v).unwrap(), expected);
    }

    #[test]
    fn primitives_boolean_null_string() {
        let v = json!({
            "true": true,
            "false": false,
            "null": null,
            "str": "hello\\nworld",
            "unicode": "☺"
        });
        let expected = r#"{"false":false,"null":null,"str":"hello\\nworld","true":true,"unicode":"☺"}"#;
        assert_eq!(canonical(&v).unwrap(), expected);
    }

    #[test]
    fn top_level_not_object_error() {
        let v = json!(42);
        assert!(canonical(&v).is_err());
        let v = json!("text");
        assert!(canonical(&v).is_err());
        let v = json!(true);
        assert!(canonical(&v).is_err());
    }

    #[test]
    fn float_with_decimal_point_rejected() {
        // serde_json parses "2.0" as an f64, which should be rejected
        let v = json!({"x": 2.0});
        assert!(canonical(&v).is_err());
        // also a genuine fractional float
        let v = json!({"y": 3.14});
        assert!(canonical(&v).is_err());
    }

    #[test]
    fn adversarial_deep_nesting() {
        // Build a deeply nested object/array structure (depth 200) to stress recursion
        fn nest(depth: usize) -> serde_json::Value {
            if depth == 0 {
                json!("leaf")
            } else if depth % 2 == 0 {
                json!({"key": nest(depth - 1)})
            } else {
                json!([nest(depth - 1)])
            }
        }
        let v = nest(200);
        // Should not panic and should produce a deterministic string
        let canon = canonical(&v).expect("canonical should succeed on deep nesting");
        // Ensure output is valid JSON (no extra whitespace)
        assert!(!canon.contains(' '));
        assert!(!canon.contains('\n'));
        assert!(!canon.contains('\t'));
        // Running twice must give same result
        assert_eq!(canon, canonical(&v).unwrap());
    }
}
