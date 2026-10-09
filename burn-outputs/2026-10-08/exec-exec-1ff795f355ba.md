# Burn execution exec-1ff795f355ba

- ts: 2026-10-08T20:32:24Z
- lane: nvidia
- task_id: task-1ffa125b7264
- kind: testgen_rs (round 4)
- objective: generate 6 unit tests for hash_record in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 9b4593f2fe13580b
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 24548
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-1ff795f355ba"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-1ff795f355ba.txt

## Output excerpt

#[cfg(test)]
mod tests_hash_record {
    use super::*;
    use serde_json::json;
    use std::collections::BTreeMap;

    #[test]
    fn hash_record_empty_object() {
        let v = json!({});
        let hash = hash_record(&v).expect("hashing empty object should succeed");
        assert_eq!(hash.len(), 64);
        assert!(hash.chars().all(|c| c.is_ascii_hexdigit()));
    }

    #[test]
    fn hash_record_nested_structure() {
        let v = json!({
            "a": [1, 2, {"x": "y"}],
            "b": null,
            "c": true
        });
        let h1 = hash_record(&v).expect("should succeed");
        let h2 = hash_record(&v).expect("should succeed");
        assert_eq!(h1, h2);
        assert_eq!(h1.len(), 64);
    }

    #[test]
    fn hash_record_unicode_keys_and_values() {
        let v = json!({
            "😀": "🚀",
            "закладка": 42,
            "ñ": []
        });
        let hash = hash_record(&v).expect("should succeed");
        assert_eq!(hash.len(), 64);
    }

    #[test]
    fn hash_record_rejects_float() {
        let v = json!({"pi": 3.14});
        assert!(hash_record(&v).is_err());
    }

    #[test]
    fn hash_record_rejects_nested_float() {
        let v = json!({"data": [1, 2.5, 3]});
        assert!(hash_record(&v).is_err());
    }

    #[test]
    fn hash_record_resists_deep_nesting_and_large_keys() {
        fn make_depth(depth: usize) -> serde_json::Value {
            if depth == 0 {
                serde_json::Value::String("leaf".into())
            } else {
                let mut map = BTreeMap::new();
                map.insert("k".repeat(1000), make_depth(depth - 1));
                serde_json::Value::Object(map)
            }
        }
        let v = make_depth(8
