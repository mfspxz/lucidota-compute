# Burn execution exec-3dd4b5860a4b

- ts: 2026-10-08T20:59:36Z
- lane: nvidia
- task_id: task-161b246bd91b
- kind: testgen_rs (round 12)
- objective: generate 6 unit tests for hash_record in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 693e0891f4749ea8
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21080
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-3dd4b5860a4b"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-3dd4b5860a4b.txt

## Output excerpt

#[cfg(test)]
mod tests_hash_record {
    use super::*;
    use serde_json::json;

    #[test]
    fn test_hash_record_simple_object() {
        let v = json!({"foo": 42});
        let h1 = hash_record(&v).expect("hash_record should succeed");
        let h2 = hash_record(&v).expect("hash_record should succeed");
        assert_eq!(h1, h2);
        assert_eq!(h1.len(), 64);
        assert!(h1.chars().all(|c| c.is_ascii_hexdigit()));
    }

    #[test]
    fn test_hash_record_nested_structure() {
        let v = json!({
            "level1": {
                "level2": [true, false, null, 0, "text"]
            },
            "alpha": "",
            "z": {}
        });
        let h1 = hash_record(&v).expect("hash_record should succeed");
        let h2 = hash_record(&v).expect("hash_record should succeed");
        assert_eq!(h1, h2);
    }

    #[test]
    fn test_hash_record_empty_array_and_object() {
        let v = json!({"arr": [], "obj": {}});
        let h1 = hash_record(&v).expect("hash_record should succeed");
        let h2 = hash_record(&v).expect("hash_record should succeed");
        assert_eq!(h1, h2);
    }

    #[test]
    fn test_hash_record_rejects_float() {
        let v = json!({"value": 3.14});
        assert!(hash_record(&v).is_err());
    }

    #[test]
    fn test_hash_record_rejects_nested_float() {
        let v = json!({"outer": {"inner": 1.5}});
        assert!(hash_record(&v).is_err());
    }

    #[test]
    fn test_hash_record_resists_huge_string() {
        let big = "a".repeat(1_000_000);
        let v = json!({"big": big});
        let h = hash_record(&v).expect("hash_record should succeed on large input");
        let h2 = hash_record(&v).expect("hash_record should succeed again");
        assert_eq!(h, h2);
        assert_eq!(h.len(), 64);
    }
}
