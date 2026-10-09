# Burn execution exec-a52c64cbdaf5

- ts: 2026-10-08T20:33:35Z
- lane: nvidia
- task_id: task-3f0b71982cfb
- kind: testgen_rs (round 4)
- objective: generate 6 unit tests for hash_record in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: e47cb5f5021d0a99
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 16964
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-a52c64cbdaf5"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-a52c64cbdaf5.txt

## Output excerpt

#[cfg(test)]
mod tests_hash_record {
    use super::*;
    use serde_json::json;

    #[test]
    fn hash_empty_object() {
        let v = json!({});
        let h = hash_record(&v).expect("hashing empty object should succeed");
        assert_eq!(h.len(), 64);
        assert_eq!(h, hash_record(&v).expect("should be deterministic"));
    }

    #[test]
    fn hash_single_field() {
        let v = json!({"foo": 42});
        let h = hash_record(&v).expect("hashing single field");
        assert_eq!(h.len(), 64);
        assert_eq!(h, hash_record(&v).expect("deterministic"));
    }

    #[test]
    fn hash_nested_structure() {
        let v = json!({
            "a": {"b": [1, 2, 3], "c": "hello"},
            "z": null
        });
        let h = hash_record(&v).expect("hashing nested");
        assert_eq!(h.len(), 64);
        assert_eq!(h, hash_record(&v).expect("deterministic"));
    }

    #[test]
    fn hash_rejects_float() {
        let v = json!({"x": 3.14});
        assert!(hash_record(&v).is_err());
    }

    #[test]
    fn hash_rejects_floats_in_array() {
        let v = json!({"arr": [1.0, 2.0]});
        assert!(hash_record(&v).is_err());
    }

    #[test]
    fn adversarial_large_input() {
        let big_str = "a".repeat(10_000);
        let v = json!({"data": big_str});
        let h = hash_record(&v).expect("hashing large input should not panic");
        assert_eq!(h.len(), 64);
        assert_eq!(h, hash_record(&v).expect("deterministic"));
    }
}
