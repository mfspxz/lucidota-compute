# Burn execution exec-ae38f5e033a2

- ts: 2026-10-08T20:55:01Z
- lane: nvidia
- task_id: task-22bacbd034db
- kind: testgen_rs (round 11)
- objective: generate 6 unit tests for hash_record in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: d7d4f5ea1f12cd0e
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 22453
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-ae38f5e033a2"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-ae38f5e033a2.txt

## Output excerpt

#[cfg(test)]
mod tests_hash_record {
    use super::*;
    use serde_json::json;

    #[test]
    fn happy_path_empty_object() {
        // CI check: hash of empty object is a stable 64‑hex string
        let v = json!({});
        let h = hash_record(&v).expect("hashing empty object should succeed");
        assert_eq!(h.len(), 64);
        assert!(h.chars().all(|c| c.is_ascii_hexdigit()));
        let h2 = hash_record(&v).expect("second hash should succeed");
        assert_eq!(h, h2);
    }

    #[test]
    fn happy_path_nested_with_arrays() {
        // CI check: nested structure yields deterministic hash
        let v = json!({
            "x": [1, 2, {"a": 3}],
            "y": {"z": null, "w": false}
        });
        let h = hash_record(&v).expect("hashing nested value should succeed");
        let h2 = hash_record(&v).expect("hash should be repeatable");
        assert_eq!(h, h2);
        // ensure output looks like hex
        assert_eq!(h.len(), 64);
        assert!(h.chars().all(|c| c.is_ascii_hexdigit()));
    }

    #[test]
    fn happy_path_large_integer() {
        // CI check: large integers are handled without panic
        let v = json!({
            "big": 9_223_372_036_854_775_807i64, // i64::MAX
            "neg": -9_223_372_036_854_775_808i64 // i64::MIN
        });
        let h = hash_record(&v).expect("hashing large ints should succeed");
        let h2 = hash_record(&v).expect("hash should be repeatable");
        assert_eq!(h, h2);
        assert_eq!(h.len(), 64);
    }

    #[test]
    fn error_path_top_level_array() {
        // CI check: non‑object top level yields Err
        let v = json!([1, 2, 3]);
        assert!(hash_record(&v).is_err());
    }

    #[test]
    fn error_path_top_level_string() {
        // CI check: non‑object top level yields Err
        let v = json!("just a string");
        assert!(hash_record(&v).is_err());
    }

    #[test]
    fn adversarial_deep_nesting_and_long_keys() {
        // CI check: extremely deep nesting or long keys does not panic
        // Build a deep object: {"a":{"a":{...}}} depth 100
        let mut deep = json!({});
        let mut cur = &mut deep;
        for _ in 0..100 {
            if let Some(obj) = cur.as_object_mut() {
                let new = json!({});
                obj.insert("a".to_string(), new);
                cur = obj.get_mut("a").unwrap();
            }
        }
        // Add a very long key (10_000 'a's) with a simple value
        let long_key = "a".repeat(10_000);
        if let Some(obj) = deep.as_object_mut() {
            obj.insert(long_key, json!(42));
        }
        let v = deep;
        let h
