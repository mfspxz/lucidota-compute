# Burn execution exec-21d9fb3ec525

- ts: 2026-10-08T20:45:17Z
- lane: nvidia
- task_id: task-1407b27e0a70
- kind: testgen_rs (round 8)
- objective: generate 6 unit tests for canonical_value in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 868154bef77bbcdd
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 23309
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-21d9fb3ec525"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-21d9fb3ec525.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_canonical_value {
    use super::*;
    use serde_json::json;

    #[test]
    fn empty_object_returns_empty_braces() {
        let v = json!({});
        assert_eq!(canonical(&v).unwrap(), r#"{}"#);
    }

    #[test]
    fn nested_mixed_types_preserves_order_and_sorts_keys() {
        let v = json!({
            "arr": [1, true, false, null, "text"],
            "obj": {"b": 2, "a": 1},
            "num": -42
        });
        let expected = r#"{"arr":[1,true,false,null,"text"],"obj":{"a":1,"b":2},"num":-42}"#;
        assert_eq!(canonical(&v).unwrap(), expected);
    }

    #[test]
    fn boundary_i64_extremes_are_kept_as_numbers() {
        let v = json!({
            "min": std::i64::MIN,
            "max": std::i64::MAX
        });
        let expected = r#"{"max":9223372036854775807,"min":-9223372036854775808}"#;
        assert_eq!(canonical(&v).unwrap(), expected);
    }

    #[test]
    fn any_f64_number_results_in_error() {
        assert!(canonical(&json!({"x": 3.14})).is_err());
        assert!(canonical(&json!({"y": -0.0})).is_err());
    }

    #[test]
    fn nan_and_inf_are_treated_as_f64_and_rejected() {
        // Construct a Value::Number that holds an f64 (NaN) – serde_json::Number::from_f64 returns None,
        // so we build the raw parts manually.
        let nan_bits: u64 = 0x7ff8_0000_0000_0000;
        let nan = ser
