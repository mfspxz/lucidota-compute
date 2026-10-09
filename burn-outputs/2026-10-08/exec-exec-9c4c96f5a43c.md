# Burn execution exec-9c4c96f5a43c

- ts: 2026-10-08T20:55:10Z
- lane: nvidia
- task_id: task-1caec2b98046
- kind: testgen_rs (round 11)
- objective: generate 6 unit tests for canonical_any in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: bc920da49e1b859f
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 32856
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-9c4c96f5a43c"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-9c4c96f5a43c.txt

## Output excerpt

#[cfg(test)]
mod tests_canonical_any {
    use super::*;
    use serde_json::{json, Map};

    #[test]
    fn empty_object() {
        let v = json!({});
        assert_eq!(canonical_any(&v).unwrap(), r#"{}"#);
    }

    #[test]
    fn array_preserves_order() {
        let v = json!([1, 2, 3]);
        assert_eq!(canonical_any(&v).unwrap(), r#"[1,2,3]"#);
    }

    #[test]
    fn nested_mixed_types_sorted_keys() {
        let v = json!({
            "z": null,
            "a": true,
            "m": "hello\nworld",
            "5": 42
        });
        assert_eq!(
            canonical_any(&v).unwrap(),
            r#"{"5":42,"a":true,"m":"hello\\nworld","z":null}"#
        );
    }

    #[test]
    fn top_level_float_rejected() {
        let v = json!(3.14);
        assert!(canonical_any(&v).is_err());
    }

    #[test]
    fn nested_float_rejected() {
        let v = json!({"arr": [1, 2.0, 3]});
        assert!(canonical_any(&v).is_err());
    }

    #[test]
    fn adversarial_deep_nesting_does_not_panic() {
        fn nest(depth: u32) -> serde_json::Value {
            if depth == 0 {
                serde_json::Value::Object(Map::new())
            } else {
                let mut m = Map::new();
                m.insert("a".to_string(), nest(depth - 1));
                serde_json::Value::Object(m)
            }
        }
        let v = nest(200);
        assert!(canonical_any(&v).is_ok());
    }
}
