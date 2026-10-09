# Burn execution exec-32b0f42825bd

- ts: 2026-10-08T20:51:38Z
- lane: nvidia
- task_id: task-81b4d69c5ef3
- kind: testgen_rs (round 10)
- objective: generate 6 unit tests for canonical_any in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 20a92a8805a88f22
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 17423
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-32b0f42825bd"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-32b0f42825bd.txt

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
    fn array_preserves_order() {
        let v = json!([{"z":1}, {"a":2}]);
        assert_eq!(canonical_any(&v).unwrap(), r#"[{"z":1},{"a":2}]"#);
    }

    #[test]
    fn large_integer_unchanged() {
        let v = json!({"big": 18446744073709551615u64});
        assert_eq!(canonical_any(&v).unwrap(), r#"{"big":18446744073709551615}"#);
    }

    #[test]
    fn float_rejected() {
        let v = json!({"x": 1.5});
        assert!(canonical_any(&v).is_err());
    }

    #[test]
    fn nested_float_error() {
        let v = json!({"a": [1, {"b": 2.0}]});
        assert!(canonical_any(&v).is_err());
    }

    #[test]
    fn adversarial_deep_nesting() {
        let mut v = json!({});
        for _ in 0..200 {
            v = json!({"a": v});
        }
        let res = canonical_any(&v);
        assert!(res.is_ok());
        let s = res.unwrap();
        assert!(s.starts_with(r#"{"a":{"a":"#));
    }
}
