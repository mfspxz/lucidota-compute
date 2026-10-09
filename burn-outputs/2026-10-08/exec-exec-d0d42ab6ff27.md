# Burn execution exec-d0d42ab6ff27

- ts: 2026-10-08T20:28:53Z
- lane: nvidia
- task_id: task-c5eb1e9f29ee
- kind: testgen_rs (round 3)
- objective: generate 6 unit tests for canonical_any in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: a0f55e0e7f3d5d36
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 10612
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-d0d42ab6ff27"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-d0d42ab6ff27.txt

## Output excerpt

#[cfg(test)]
mod tests_canonical_any {
    use super::*;
    use serde_json::json;

    #[test]
    fn empty_object() {
        let v = json!({});
        assert_eq!(canonical_any(&v).unwrap(), r#"{}"#);
    }

    #[test]
    fn primitive_values() {
        assert_eq!(canonical_any(&json!(42)).unwrap(), "42");
        assert_eq!(canonical_any(&json!(true)).unwrap(), "true");
        assert_eq!(canonical_any(&json!(false)).unwrap(), "false");
        assert_eq!(canonical_any(&json!(null)).unwrap(), "null");
        assert_eq!(canonical_any(&json!("hello")).unwrap(), r#""hello""#);
    }

    #[test]
    fn nested_arrays_and_objects() {
        let v = json!({
            "a": [
                {"z": 1, "a": 2},
                {"b": 3}
            ],
            "c": 0
        });
        // Expected: array order kept, inner objects sorted, outer keys sorted
        let expected = r#"{"a":[{"a":2,"z":1},{"b":3}],"c":0}"#;
        assert_eq!(canonical_any(&v).unwrap(), expected);
    }

    #[test]
    fn rejects_floats() {
        assert!(canonical_any(&json!({"x": 1.5})).is_err());
        assert!(canonical_any(&json!([1.0, 2.0])).is_err());
    }

    #[test]
    fn rejects_nested_floats() {
        let v = json!({
            "list": [{"valid": 5}, {"bad": 3.14}],
            "obj": {"inner": {"float": 2.71}}
        });
        assert!(canonical_any(&v).is_err());
    }

    #[test]
    fn adversarial_deep_nesting() {
        fn build(depth: usize) -> Value {
            if depth == 0 {
                json!(null)
            } else {
                json!({"level": build(depth - 1)})
            }
        }
        let deep = build(2000); // well beyond typical stack limits
        // Should not panic; should produce a canonical string
        let res = canonical_any(&deep);
        assert!(res.is_ok());
        // Spot‑check that the outermost structure is present
        let s = res.unwrap();
        assert!(s.starts_with(r#"{"level":"#));
        assert!(s.ends_with('}'));
    }
}
