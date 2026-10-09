# Burn execution exec-f1182c864e85

- ts: 2026-10-08T21:15:09Z
- lane: nvidia
- task_id: task-8abc2a044dd4
- kind: testgen_rs (round 17)
- objective: generate 6 unit tests for canonical in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 7e5f7659a6f66c24
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=no, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 52596
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-f1182c864e85"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-f1182c864e85.txt

## Output excerpt

#[cfg(test)]
mod tests_canonical {
    use super::*;
    use serde_json::json;

    #[test]
    fn empty_object() {
        let v = json!({});
        assert_eq!(canonical(&v).unwrap(), "{}");
    }

    #[test]
    fn nested_arrays_preserve_order() {
        let v = json!({
            "a": [
                { "z": 1, "a": 2 }
            ],
            "b": 3
        });
        let expected = r#"{"a":[{"a":2,"z":1}],"b":3}"#;
        assert_eq!(canonical(&v).unwrap(), expected);
    }

    #[test]
    fn deep_nesting() {
        let mut v = json!({});
        let mut cur = &mut v;
        for _ in 0..10 {
            if let serde_json::Value::Object(ref mut m) = cur {
                m.insert("k".to_string(), json!({}));
                if let Some(serde_json::Value::Object(next)) = m.get_mut("k") {
                    cur = next;
                } else {
                    panic!("unexpected");
                }
            } else {
                panic!("unexpected");
            }
        }
        assert!(canonical(&v).is_ok());
    }

    #[test]
    fn top_level_not_object_error() {
        let v = json!([1, 2, 3]);
        assert!(canonical(&v).is_err());
    }

    #[test]
    fn float_rejected_nested() {
        let v = json!({ "x": { "y": 1.5 } });
        assert!(canonical(&v).is_err());
    }

    #[test]
    fn adversarial_unicode_null_in_key() {
        let v = json!({ "\u0000": 42 });
        let expected = r#"{"\\u0000":42}"#;
        assert_eq!(canonical(&v).unwrap(), expected);
    }
}
