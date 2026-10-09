# Burn execution exec-302b7ecede4c

- ts: 2026-10-08T20:11:43Z
- lane: nvidia
- task_id: task-495ab32a9213
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for canonical in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: d55608346a5e3924
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21267
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-302b7ecede4c"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-302b7ecede4c.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_canonical {
    use super::*;
    use serde_json::json;
    use serde_json::Map;

    #[test]
    fn empty_object() {
        let v = json!({});
        assert_eq!(canonical(&v).unwrap(), r#"{}"#);
    }

    #[test]
    fn nested_arrays_sorted_keys() {
        let v = json!({
            "c": [{"z": 1, "a": 2}],
            "a": {"x": 9, "b": [5, {"y": 3}]}
        });
        let can = canonical(&v).unwrap();
        let can_any = canonical_any(&v).unwrap();
        assert_eq!(can, can_any);
    }

    #[test]
    fn boundary_integer_range() {
        let max = json!({"max": 9_223_372_036_854_775_807i64});
        let min = json!({"min": -9_223_372_036_854_775_808i64});
        assert!(canonical(&max).is_ok());
        assert!(canonical(&min).is_ok());
        let s_max = canonical(&max).unwrap();
        let s_min = canonical(&min).unwrap();
        assert!(s_max.contains(r#""max":9223372036854775807"#));
        assert!(s_min.contains(r#""min":-9223372036854775808"#));
    }

    #[test]
    fn error_top_level_not_object() {
        assert!(canonical(&json!([1,2,3])).is_err());
        assert!(canonical(&json!("hello")).is_err());
        assert!(canonical(&json!(42)).is_err());
    }

    #[test]
    fn error_float_rejected_in_nested() {
        assert!(canonical(&json!({"arr": [1.0, 2]})).is_err());
        assert!(canonical(&json!({"outer": {"inner": 3.14}})).is_err());
    }

    #[test]
    fn adversarial_duplicate_keys() {
        let mut m = Map::new();
        m.insert("a".to_string(), json!(1));
        m.insert("a".to_string(), json!(2)); // later overwrites
        let v = serde_json::Value::Object(m);
        let canon = canonical(&v).unwrap();
        assert_eq!(canon, r#"{"a":2}"#);
    }
}
```
