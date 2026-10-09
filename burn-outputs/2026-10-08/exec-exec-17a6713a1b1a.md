# Burn execution exec-17a6713a1b1a

- ts: 2026-10-08T20:12:23Z
- lane: nvidia
- task_id: task-d3b5b9ede471
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for keys_sorted_no_whitespace in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 28e15c01279530a2
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 55092
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-17a6713a1b1a"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-17a6713a1b1a.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_keys_sorted_no_whitespace {
    use super::*;
    use serde_json::json;

    #[test]
    fn test_simple_object() {
        let v = json!({ "b": 2, "a": 1 });
        assert_eq!(keys_sorted_no_whitespace(&v).unwrap(), r#"{"a":1,"b":2}"#);
    }

    #[test]
    fn test_nested_object() {
        let v = json!({ "z": 1, "a": { "y": 2, "b": 3 } });
        assert_eq!(keys_sorted_no_whitespace(&v).unwrap(), r#"{"a":{"b":3,"y":2},"z":1}"#);
    }

    #[test]
    fn test_empty_and_single_key() {
        let v = json!({});
        assert_eq!(keys_sorted_no_whitespace(&v).unwrap(), r#"{}"#);
        let v = json!({ "only": 42 });
        assert_eq!(keys_sorted_no_whitespace(&v).unwrap(), r#"{"only":42}"#);
    }

    #[test]
    fn test_error_on_array() {
        let v = json!([1, 2, 3]);
        assert!(keys_sorted_no_whitespace(&v).is_err());
    }

    #[test]
    fn test_error_on_primitive() {
        let v = json!(null);
        assert!(keys_sorted_no_whitespace(&v).is_err());
        let v = json!(true);
        assert!(keys_sorted_no_whitespace(&v).is_err());
        let v = json!(3.14);
        assert!(keys_sorted_no_whitespace(&v).is_err());
    }

    #[test]
    #[should_panic]
    fn test_adversarial_malformed_input() {
        // Hostile caller supplies a JSON containing a float, which the function rejects.
        // Unwrapping the Err should panic, demonstrating improper use.
        let v = json!({ "x": 1.5 });
        let _ = keys_sorted
