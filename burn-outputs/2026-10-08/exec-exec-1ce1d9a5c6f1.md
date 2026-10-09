# Burn execution exec-1ce1d9a5c6f1

- ts: 2026-10-08T20:11:36Z
- lane: nvidia
- task_id: task-aa4ec47446a8
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for canonical_any in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 24ad6cc69126dcde
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 13170
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-1ce1d9a5c6f1"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-1ce1d9a5c6f1.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_canonical_any {
    use super::*;
    use serde_json::json;

    #[test]
    fn empty_object() {
        assert_eq!(canonical_any(&json!({})).unwrap(), r#"{}"#);
    }

    #[test]
    fn nested_mixed_types() {
        let v = json!({
            "c": [1, "b", false, null],
            "a": {"x": 10}
        });
        assert_eq!(
            canonical_any(&v).unwrap(),
            r#"{"a":{"x":10},"c":[1,"b",false,null]}"#
        );
    }

    #[test]
    fn max_integer_handled() {
        let v = json!({"big": 9223372036854775807});
        assert_eq!(
            canonical_any(&v).unwrap(),
            r#"{"big":9223372036854775807}"#
        );
    }

    #[test]
    fn float_is_rejected() {
        assert!(canonical_any(&json!({"x": 1.5})).is_err());
    }

    #[test]
    fn infinity_is_rejected() {
        assert!(canonical_any(&json!({"x": 1.0 / 0.0})).is_err());
    }

    #[test]
    fn deep_nesting_does_not_panic() {
        let mut v = json!(null);
        for _ in 0..100 {
            v = json!({"level": v});
        }
        // Should not panic; we just ensure a result is produced.
        let _ = canonical_any(&v);
    }
}
```
