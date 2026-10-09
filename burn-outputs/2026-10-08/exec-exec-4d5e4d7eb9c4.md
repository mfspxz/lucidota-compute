# Burn execution exec-4d5e4d7eb9c4

- ts: 2026-10-08T20:35:29Z
- lane: nvidia
- task_id: task-18484dfc0b2b
- kind: testgen_rs (round 5)
- objective: generate 6 unit tests for hash_record in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 0b5b6bc31be93984
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15521
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-4d5e4d7eb9c4"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-4d5e4d7eb9c4.txt

## Output excerpt

#[cfg(test)]
mod tests_hash_record {
    use super::*;
    use serde_json::json;

    fn assert_hex_hash(s: &str) {
        assert_eq!(s.len(), 64);
        assert!(s.chars().all(|c| c.is_ascii_hexdigit()));
    }

    #[test]
    fn hash_simple_sorted() {
        let v = json!({"z": 1, "a": {"y": 2, "b": 3}});
        let h = hash_record(&v).expect("hash should succeed");
        assert_hex_hash(&h);
    }

    #[test]
    fn hash_nested_with_array() {
        let v = json!({
            "foo": [1, 2, {"x": 9}],
            "bar": {"baz": null}
        });
        let h = hash_record(&v).expect("hash should succeed");
        assert_hex_hash(&h);
    }

    #[test]
    fn hash_empty_object() {
        let v = json!({});
        let h = hash_record(&v).expect("hash should succeed");
        assert_hex_hash(&h);
    }

    #[test]
    fn hash_rejects_float() {
        let v = json!({"x": 1.5});
        assert!(hash_record(&v).is_err());
    }

    #[test]
    fn hash_rejects_top_level_array() {
        let v = json!([1, 2, 3]);
        assert!(hash_record(&v).is_err());
    }

    #[test]
    fn hash_adversarial_unicode_keys() {
        let v = json!({
            "😀": "smile",
            "中": "中国",
            "🚀🌟": {"nested": 42}
        });
        let h = hash_record(&v).expect("hash should succeed");
        assert_hex_hash(&h);
    }
}
