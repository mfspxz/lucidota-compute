# Burn execution exec-964839e202eb

- ts: 2026-10-08T20:35:28Z
- lane: nvidia
- task_id: task-e3f003186fb7
- kind: testgen_rs (round 5)
- objective: generate 6 unit tests for canonical_any in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 332cd2e26d7213ed
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 17563
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-964839e202eb"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-964839e202eb.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_canonical_any {
    use super::*;
    use serde_json::json;

    #[test]
    fn empty_object_canonicalizes_to_empty_braces() {
        assert_eq!(canonical_any(&json!({})).unwrap(), "{}");
    }

    #[test]
    fn simple_object_keys_are_sorted() {
        let v = json!({"z": 1, "a": 2, "m": 3});
        assert_eq!(canonical_any(&v).unwrap(), r#"{"a":2,"m":3,"z":1}"#);
    }

    #[test]
    fn array_of_primitives_is_preserved() {
        let v = json!([null, true, false, 42, "-"]);
        assert_eq!(canonical_any(&v).unwrap(), r#"[null,true,false,42,"-"]"#);
    }

    #[test]
    fn top_level_float_is_rejected() {
        assert!(canonical_any(&json!({"x": 1.5})).is_err());
    }

    #[test]
    fn nested_float_is_rejected() {
        let v = json!({"inner": {"bad": 3.14}});
        assert!(canonical_any(&v).is_err());
    }

    #[test]
    fn float_disguised_as_integer_is_rejected() {
        // serde_json stores 1.0 as an F64 variant, triggering the float error.
        assert!(canonical_any(&json!({"val": 1.0})).is_err());
    }
}
```
