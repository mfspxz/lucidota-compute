# Burn execution exec-7e263275b99b

- ts: 2026-10-08T20:22:37Z
- lane: nvidia
- task_id: task-e4e3241c6f48
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for canonical_any in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 110092d3aeec374a
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 20706
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-7e263275b99b"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-7e263275b99b.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_canonical_any {
    use super::*;
    use serde_json::json;

    #[test]
    fn happy_simple_object() {
        let v = json!({"b": 2, "a": 1});
        assert_eq!(canonical_any(&v).unwrap(), r#"{"a":1,"b":2}"#);
    }

    #[test]
    fn happy_nested_structure() {
        let v = json!({
            "z": [9, 1, {"y": 2, "x": 3}],
            "a": {"c": 3, "b": 2},
            "m": null
        });
        let expected = r#"{"a":{"b":2,"c":3},"m":null,"z":[9,1,{"x":3,"y":2}]}"#;
        assert_eq!(canonical_any(&v).unwrap(), expected);
    }

    #[test]
    fn happy_boundary_values() {
        let v = json!({
            "empty_obj": {},
            "empty_arr": [],
            "null": null,
            "bool_true": true,
            "bool_false": false,
            "zero": 0,
            "neg_one": -1,
            "big_int": 9223372036854775807i64
        });
        let expected = r#"{"big_int":9223372036854775807,"bool_false":false,"bool_true":true,"empty_arr":[],"empty_obj":{},"neg_one":-1,"null":null,"zero":0}"#;
        assert_eq!(canonical_any(&v).unwrap(), expected);
    }

    #[test]
    fn error_float_rejected() {
        assert!(canonical_any(&json!({"x": 1.5})).is_err());
        assert!(canonical_any(&json!({"nan": 0.0/0.0})).is_err());
        assert!(canonical_any(&json!({"inf": 1.0/0.0})).is_err());
    }

    #[test]
    fn error_deep_recursion_limit() {
        let mut v = json!({});
        let mut cur = &mut v;
        for _ in 0..1000 {
            if let serde_json::Value::Object(map) = cur {
                let mut new = serde_json::Map::new();
                new.insert("next".to_string(), serde_json::Value::Object(serde_json::Map::new()));
                map.insert("level".to_string(), serde_json::Value::Object(new));
                if let serde_json::Value::Object(next_map) = map.get_mut("level").unwrap() {
                    cur = next_map;
                } else {
                    break;
                }
            } else {
                break;
            }
        }
        assert!(canonical_any(&v).is_ok());
    }

    #[test]
    fn adversarial_hostile_keys_with_control_chars() {
        let key = "foo\nbar";
        let v = json!({key: 42});
        let out = canonical_any(&v).unwrap();
        assert
