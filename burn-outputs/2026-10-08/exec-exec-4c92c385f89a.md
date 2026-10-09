# Burn execution exec-4c92c385f89a

- ts: 2026-10-08T20:20:46Z
- lane: nvidia
- task_id: task-81134d604ea8
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for keys_sorted_no_whitespace in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: f44e84bdd3d5ed24
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19905
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-4c92c385f89a"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-4c92c385f89a.txt

## Output excerpt

#[cfg(test)]
mod tests_keys_sorted_no_whitespace {
    use super::*;
    use serde_json::{json, Map, Value};

    #[test]
    fn empty_object() {
        let v = json!({});
        assert_eq!(canonical(&v).unwrap(), "{}");
    }

    #[test]
    fn single_key() {
        let v = json!({"x": 42});
        assert_eq!(canonical(&v).unwrap(), r#"{"x":42}"#);
    }

    #[test]
    fn nested_empty_objects() {
        let v = json!({"a": {}, "b": {}});
        assert_eq!(canonical(&v).unwrap(), r#"{"a":{},"b":{}}"#);
    }

    #[test]
    fn rejects_float() {
        assert!(canonical(&json!({"x": 1.5})).is_err());
    }

    #[test]
    fn rejects_array() {
        assert!(canonical(&json!(["a", "b"])).is_err());
    }

    #[test]
    fn adversarial_deep_nesting() {
        // Build a deeply nested object (depth 1000) to test for panics/stack overflow.
        let mut v = Value::Object(Map::new());
        let mut cur = &mut v;
        for _ in 0..1000 {
            let mut map = Map::new();
            map.insert("key".to_string(), cur.take());
            *cur = Value::Object(map);
        }
        let res = canonical(&v);
        assert!(res.is_ok(), "canonical should not panic on deep nesting");
        let s = res.unwrap();
        assert!(!s.is_empty());
    }
}
