# Burn execution exec-4fafbb8e21e2

- ts: 2026-10-08T20:15:11Z
- lane: nvidia
- task_id: task-f5385e3ac450
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for keys_sorted_no_whitespace in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: a5849098d698b52b
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 30197
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-4fafbb8e21e2"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-4fafbb8e21e2.txt

## Output excerpt

#[cfg(test)]
mod tests_keys_sorted_no_whitespace {
    use super::canonical;
    use serde_json::json;

    #[test]
    fn empty_object() {
        let v = json!({});
        assert_eq!(canonical(&v).unwrap(), r#"{}"#);
    }

    #[test]
    fn single_key() {
        let v = json!({"answer": 42});
        assert_eq!(canonical(&v).unwrap(), r#"{"answer":42}"#);
    }

    #[test]
    fn keys_sorted_lexicographically() {
        let v = json!({"z": 1, "a": 2, "m": 3});
        assert_eq!(canonical(&v).unwrap(), r#"{"a":2,"m":3,"z":1}"#);
    }

    #[test]
    fn rejects_float() {
        assert!(canonical(&json!({"x": 1.5})).is_err());
    }

    #[test]
    fn rejects_non_integer_number() {
        assert!(canonical(&json!({"value": 2.3})).is_err());
    }

    #[test]
    fn duplicate_keys_are_deduped_and_sorted() {
        // JSON parser keeps the last value for duplicate keys.
        let v = json!({"a": 1, "b": 2, "a": 3});
        // After parsing: {"a":3, "b":2} → sorted keys: "a", "b"
        assert_eq!(canonical(&v).unwrap(), r#"{"a":3,"b":2}"#);
    }
}
