# Burn execution exec-4241051afcfc

- ts: 2026-10-08T21:04:49Z
- lane: nvidia
- task_id: task-dc4c8dd7a6ac
- kind: testgen_rs (round 14)
- objective: generate 6 unit tests for canonical in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 66e6c69d7c084714
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 24663
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-4241051afcfc"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-4241051afcfc.txt

## Output excerpt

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
    fn nested_array_order_preserved() {
        let v = json!({"arr": [{"z":1,"a":2}, [3,2,1]]});
        assert_eq!(canonical(&v).unwrap(), r#"{"arr":[{"a":2,"z":1},[3,2,1]]}"#);
    }

    #[test]
    fn canonical_any_works_for_array() {
        let v = json!([{"c":3,"a":1,"b":2}]);
        assert_eq!(canonical_any(&v).unwrap(), r#"[{"a":1,"b":2,"c":3}]"#);
    }

    #[test]
    fn top_level_non_object_error() {
        let v = json!(42);
        assert!(canonical(&v).is_err());
        assert!(canonical_any(&v).is_ok());
    }

    #[test]
    fn float_rejected_even_nested() {
        let v = json!({"a": {"b": 1.5}});
        assert!(canonical(&v).is_err());
        assert!(canonical_any(&v).is_err());
    }

    #[test]
    fn adversarial_deep_nesting() {
        let mut v = serde_json::Value::Object(Map::new());
        for _ in 0..1000 {
            let mut m = Map::new();
            m.insert("key".to_string(), v);
            v = serde_json::Value::Object(m);
        }
        let res = canonical(&v);
        assert!(res.is_ok());
        let s = res.unwrap();
        assert!(s.starts_with("{".repeat(1000)));
    }
}
