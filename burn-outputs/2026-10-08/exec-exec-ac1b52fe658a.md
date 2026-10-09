# Burn execution exec-ac1b52fe658a

- ts: 2026-10-08T20:45:18Z
- lane: nvidia
- task_id: task-de94b118440e
- kind: testgen_rs (round 8)
- objective: generate 6 unit tests for canonical_any in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 5b19f896b545dd70
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 25466
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-ac1b52fe658a"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-ac1b52fe658a.txt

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
    fn nested_sorted_keys() {
        let v = json!({"c": 3, "a": {"x": 1, "y": 2}, "b": [5, 4]});
        let expected = r#"{"a":{"x":1,"y":2},"b":[5,4],"c":3}"#;
        assert_eq!(canonical_any(&v).unwrap(), expected);
    }

    #[test]
    fn boundary_integer_limits() {
        let v = json!({
            "min_i64": std::i64::MIN,
            "max_i64": std::i64::MAX,
            "max_u64": std::u64::MAX
        });
        let res = canonical_any(&v).expect("should succeed");
        assert!(res.contains(std::i64::MIN.to_string().as_str()));
        assert!(res.contains(std::i64::MAX.to_string().as_str()));
        assert!(res.contains(std::u64::MAX.to_string().as_str()));
    }

    #[test]
    fn error_float_rejected() {
        let v = json!({"pi": 3.14});
        assert!(canonical_any(&v).is_err());
    }

    #[test]
    fn error_nested_float() {
        let v = json!({"data": [1, 2.0, 3]});
        assert!(canonical_any(&v).is_err());
    }

    #[test]
    fn adversarial_deep_nesting() {
        let mut v = json!({});
        for _ in 0..200 {
            v = json!({"a": v});
        }
        let res = canonical_any(&v).expect("deep nesting should not panic");
        assert!(res.starts_with(r#"{"a":{"a""#));
    }
}
