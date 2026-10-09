# Burn execution exec-114973fbc634

- ts: 2026-10-08T20:13:03Z
- lane: nvidia
- task_id: task-ba4cef338198
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for keys_sorted_no_whitespace in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: d682ffbda71a6e6c
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 16362
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-114973fbc634"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-114973fbc634.txt

## Output excerpt

#[cfg(test)]
mod tests_keys_sorted_no_whitespace {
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
    fn single_key() {
        let v = json!({"x": 42});
        assert_eq!(canonical(&v).unwrap(), r#"{"x":42}"#);
    }

    #[test]
    fn nested_arrays_and_objects() {
        let v = json!({
            "c": [{"b": 2, "a": 1}],
            "a": null,
            "b": {"z": 9, "y": 8}
        });
        assert_eq!(
            canonical(&v).unwrap(),
            r#"{"a":null,"b":{"y":8,"z":9},"c":[{"a":1,"b":2}]}"#
        );
    }

    #[test]
    fn rejects_negative_float() {
        assert!(canonical(&json!({"x": -2.3})).is_err());
    }

    #[test]
    fn rejects_non_integer_number() {
        // Using a fractional number that serde_json represents as a Number variant.
        assert!(canonical(&json!({"x": 3.14})).is_err());
    }

    #[test]
    fn adversarial_deep_nesting_does_not_panic() {
        fn make_depth(d: usize) -> Value {
            if d == 0 {
                Value::Number(0.into())
            } else {
                let mut m = Map::new();
                m.insert("next".to_string(), make_depth(d - 1));
                Value::Object(m)
            }
        }

        let mut outer = Map::new();
        outer.insert("a".to_string(), make_depth(100));
        let v = Value::Object(outer);

        // Should return Ok(_) without exhausting the stack.
        let res = canonical(&v).expect("canonical should not panic on deep nesting");
        assert!(res.starts_with(r#"{"a":{"next":"#));
    }
}
