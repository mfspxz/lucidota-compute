# Burn execution exec-57657e3bd460

- ts: 2026-10-08T20:37:16Z
- lane: nvidia
- task_id: task-b93d9fcc59ab
- kind: testgen_rs (round 5)
- objective: generate 6 unit tests for keys_sorted_no_whitespace in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 5d12152d41700849
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 42046
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-57657e3bd460"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-57657e3bd460.txt

## Output excerpt

#[cfg(test)]
mod tests_keys_sorted_no_whitespace {
    use super::canonical;
    use serde_json::{json, Value, Map};

    #[test]
    fn empty_object_sorted_no_whitespace() {
        let v = json!({});
        assert_eq!(canonical(&v).unwrap(), r#"{}"#);
    }

    #[test]
    fn single_key_sorted_no_whitespace() {
        let v = json!({"answer": 42});
        assert_eq!(canonical(&v).unwrap(), r#"{"answer":42}"#);
    }

    #[test]
    fn nested_multiple_keys_sorted_no_whitespace() {
        let v = json!({"c": {"z": 1, "a": 2}, "b": 3});
        assert_eq!(canonical(&v).unwrap(), r#"{"b":3,"c":{"a":2,"z":1}}"#);
    }

    #[test]
    fn rejects_float_values() {
        let v = json!({"x": 1.5});
        assert!(canonical(&v).is_err());
    }

    #[test]
    fn rejects_non_finite_numbers() {
        // NaN and Infinity are not valid JSON numbers; serde_json parses them as literals.
        let v_nan: Value = serde_json::from_str(r#"{"x": NaN}"#).expect("valid literal");
        let v_inf: Value = serde_json::from_str(r#"{"x": Infinity}"#).expect("valid literal");
        assert!(canonical(&v_nan).is_err());
        assert!(canonical(&v_inf).is_err());
    }

    #[test]
    fn adversarial_deep_nesting_does_not_panic() {
        // Build an object nested 1000 levels deep.
        let mut v = Value::Object(Map::new());
        let mut cur = &mut v;
        for _ in 0..1000 {
            let mut next = Map::new();
            next.insert("next".to_string(), Value::Object(Map::new()));
            *cur = Value::Object(next);
            if let Value::Object(ref mut map) = cur {
                cur = map.get_mut("next").unwrap();
            }
        }
        // The innermost object is empty; canonicalization should succeed (no panic).
        let res = canonical(&v);
        assert!(res.is_ok());
    }
}
