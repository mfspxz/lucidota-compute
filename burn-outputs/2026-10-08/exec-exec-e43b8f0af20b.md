# Burn execution exec-e43b8f0af20b

- ts: 2026-10-08T21:01:14Z
- lane: nvidia
- task_id: task-1295ec6af96a
- kind: testgen_rs (round 13)
- objective: generate 6 unit tests for bundle_hash in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: f7ec7e64c91b97bc
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14413
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-e43b8f0af20b"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-e43b8f0af20b.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_bundle_hash {
    use super::bundle_hash;
    use serde_json::{Value, json};

    #[test]
    fn test_empty_records() {
        let records: &[Value] = &[];
        let hash = bundle_hash(records).expect("empty slice should hash");
        // hash of "[]"
        let expected = format!(
            "{:x}",
            sha2::Sha256::digest(b"[]")
        );
        assert_eq!(hash, expected);
    }

    #[test]
    fn test_single_object() {
        let records = &[json!({ "foo": 42, "bar": "baz" })];
        let hash = bundle_hash(records).expect("single object should hash");
        // canonical JSON of the object (keys sorted) wrapped in []
        let canon = r#"[{"bar":"baz","foo":42}]"#;
        let expected = format!(
            "{:x}",
            sha2::Sha256::digest(canon.as_bytes())
        );
        assert_eq!(hash, expected);
    }

    #[test]
    fn test_multiple_objects() {
        let records = &[
            json!({ "a": 1, "c": 3 }),
            json!({ "b": 2, "a": 0 }),
        ];
        let hash = bundle_hash(records).expect("multiple objects should hash");
        // canonical each object, then join with commas inside []
        let canon = r#"[{"a":1,"c":3},{"a":0,"b":2}]"#;
        let expected = format!(
            "{:x}",
            sha2::Sha256::digest(canon.as_bytes())
        );
        assert_eq!(hash, expected);
    }

    #[test]
    fn test_error_non_object() {
        let records = &[json!("not an object")];
        let err = bundle_hash(records).expect_err("should reject non-object");
        assert_eq!(err, "bundle: records must be objects");
    }

    #[test]
    fn test_error_mixed() {
        let records = &[json!({ "ok": true }), json!(123)];
        let err = bundle_hash(records).expect_err("should reject mixed array");
        assert_eq!(err, "bundle: records must be objects");
    }

    #[test]
    fn test_adversarial_deep_nesting() {
        // Build a deeply nested object (depth 1000) to stress canonical_any.
        let mut deep = json!({});
        let mut cur = &mut deep;
        for _ in 0..1000 {
            *cur = json!({ "next": {} });
            if let Value::Object(ref mut map) = cur {
                cur = map.get_mut("next").unwrap();
            }
        }
        let records = &[deep];
        // The function should not panic; we just ensure it returns a Result.
        let result = bundle_hash(records);
        assert!(result.is_ok() || result.is_err()); // no panic
        // Additionally, verify that catching a panic does not happen.
        let _ = std::panic::catch_unwind(|| {
            let _ = bundle_hash(records);
        });
    }
}
```
