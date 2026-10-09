# Burn execution exec-81753d5f06f4

- ts: 2026-10-08T21:17:45Z
- lane: nvidia
- task_id: task-5d6b37a1de54
- kind: testgen_rs (round 18)
- objective: generate 6 unit tests for canonical in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 6216b985495b046d
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=no, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 13096
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-81753d5f06f4"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-81753d5f06f4.txt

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
    fn nested_array_of_objects() {
        let v = json!({
            "records": [
                {"z": 1, "a": 2},
                {"a": 0, "z": 9}
            ]
        });
        // inner objects should have sorted keys, array order preserved
        assert_eq!(
            canonical(&v).unwrap(),
            r#"{"records":[{"a":2,"z":1},{"a":0,"z":9}]}"#
        );
    }

    #[test]
    fn large_integer_preserved() {
        let big = i64::MAX;
        let v = json!({"value": big});
        assert_eq!(canonical(&v).unwrap(), r#"{"value":9223372036854775807}"#);
    }

    #[test]
    fn top_level_not_object_error() {
        let v = json!(["a", "b"]);
        assert!(canonical(&v).is_err());
        let v = json!(42);
        assert!(canonical(&v).is_err());
        let v = json!(true);
        assert!(canonical(&v).is_err());
    }

    #[test]
    fn float_rejected_error() {
        assert!(canonical(&json!({"x": 1.5})).is_err());
        assert!(canonical(&json!({"nan": 0.0/0.0})).is_err());
        assert!(canonical(&json!({"inf": 1.0/0.0})).is_err());
    }

    #[test]
    fn adversarial_deep_nesting() {
        // Build a deeply nested object (depth 100) with keys in reverse order
        let mut v = json!({});
        {
            let mut cur = &mut v;
            for i in (0..100).rev() {
                if let serde_json::Value::Object(ref mut map) = cur {
                    map.insert(format!("k{}", i), json!({}));
                    cur = map.get_mut(&format!("k{}", i)).unwrap();
                }
            }
        }
        // Should not panic and produce a deterministic string
        let res = canonical(&v).unwrap();
        // Verify that the outermost braces are present and no whitespace
        assert!(!res.contains(' '));
        assert!(!res.contains('\n'));
        assert_eq!(res.chars().nth(0), Some('{'));
        assert_eq!(res.chars().last(), Some('}'));
    }
}
