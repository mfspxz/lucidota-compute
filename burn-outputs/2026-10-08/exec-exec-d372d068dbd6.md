# Burn execution exec-d372d068dbd6

- ts: 2026-10-08T20:25:46Z
- lane: nvidia
- task_id: task-bfe6906d8569
- kind: testgen_rs (round 2)
- objective: generate 6 unit tests for canonical in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 238054537185946e
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18558
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-d372d068dbd6"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-d372d068dbd6.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_canonical {
    use super::*;
    use serde_json::{json, Value, Map};

    #[test]
    fn empty_object() {
        let v = json!({});
        assert_eq!(canonical(&v).unwrap(), r#"{}"#);
    }

    #[test]
    fn nested_array_any_preserves_order_and_sorts_inner_objects() {
        // Array order must stay the same; inner objects get key‑sorted.
        let v = json!([
            {"z": 1, "a": 2},
            {"b": 3}
        ]);
        let expected = r#"[{"a":2,"z":1},{"b":3}]"#;
        assert_eq!(canonical_any(&v).unwrap(), expected);
    }

    #[test]
    fn int64_bounds_are_kept() {
        let v = json!({
            "min": std::i64::MIN,
            "max": std::i64::MAX
        });
        let out = canonical(&v).unwrap();
        // Ensure numbers are not turned into floats.
        assert!(!out.contains(".0"));
        // Spot‑check that the values appear.
        assert!(out.contains(&std::i64::MIN.to_string()));
        assert!(out.contains(&std::i64::MAX.to_string()));
    }

    #[test]
    fn float_rejected_even_when_nested() {
        let v = json!({"inner": {"x": 1.5}});
        assert!(canonical(&v).is_err());
    }

    #[test]
    fn top_level_must_be_object_for_canonical() {
        let v = json!([1, 2, 3]);
        assert!(canonical(&v).is_err());
    }

    #[test]
    fn large_object_adversarial_does_not_panic() {
        // Build an object with many keys to stress memory/alloc handling.
        let mut map = Map::new();
        for i in 0..10_000usize {
            map.insert(format!("key_{:05}", i), json!(null));
        }
        let v = Value::Object(map);
        let canonical_bytes = canonical(&v).expect("canonical should succeed on large object");
        // Basic sanity: output length grows with number of keys.
        assert!(canonical_bytes.len() > 50_000);
        // Ensure it's valid JSON and starts/ends with braces.
        assert!(canonical_bytes.starts_with('{') && canonical_bytes.ends_with('}'));
    }
}
```
