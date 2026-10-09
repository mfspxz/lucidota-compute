# Burn execution exec-1a955ea33f46

- ts: 2026-10-08T20:14:55Z
- lane: nvidia
- task_id: task-5072d02aa801
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for canonical in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: feb8c2144f1b5b11
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 20379
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-1a955ea33f46"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-1a955ea33f46.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_canonical {
    use super::*;
    use serde_json::{json, Map, Value};

    #[test]
    fn empty_object() {
        let v = json!({});
        assert_eq!(canonical(&v).unwrap(), r#"{}"#);
    }

    #[test]
    fn single_key_sorted() {
        let v = json!({"z": 9});
        assert_eq!(canonical(&v).unwrap(), r#"{"z":9}"#);
    }

    #[test]
    fn nested_arrays_and_objects() {
        let v = json!({
            "c": [{"y": 2, "x": 1}, null, true],
            "a": {"b": 2, "a": 1},
            "b": false
        });
        // Expected: keys sorted a,b,c; inside objects keys sorted; array order preserved.
        let expected = r#"{"a":{"a":1,"b":2},"b":false,"c":[{"x":1,"y":2},null,true]}"#;
        assert_eq!(canonical(&v).unwrap(), expected);
    }

    #[test]
    fn top_level_must_be_object() {
        let v = json!([1, 2, 3]);
        assert!(canonical(&v).is_err());
        let v = json!("hello");
        assert!(canonical(&v).is_err());
        let v = json!(42);
        assert!(canonical(&v).is_err());
    }

    #[test]
    fn floats_are_rejected() {
        assert!(canonical(&json!({"pi": 3.14})).is_err());
        assert!(canonical(&json!({"neg": -0.001})).is_err());
        assert!(canonical(&json!({"zero": 0.0})).is_err()); // 0.0 is stored as f64
    }

    #[test]
    fn adversarial_deep_nesting_does_not_panic() {
        let depth = 200; // deep enough to stress recursion, still manageable
        let mut current = Value::Null;
        for _ in 0..depth {
            let mut m = Map::new();
            m.insert("k".to_string(), current.clone());
            current = Value::Object(m);
        }
        // The structure is a chain of objects each with a single key "k".
        // canonical should succeed (no floats, all keys sort trivially).
        let result = canonical(&current);
        assert!(result.is_ok(), "canonical should not panic on deep nesting");
        // Optionally verify the output begins with the expected number of braces.
        let out = result.unwrap();
        let expected_start = "{".repeat(depth + 1); // each level adds an opening brace
        assert!(out.starts_with(&expected_start));
        // Similarly, it should end with the same number of closing braces.
        let expected_end = "}".repeat(depth + 1);
        assert!(out.ends_with(&expected_end));
    }
}
```
