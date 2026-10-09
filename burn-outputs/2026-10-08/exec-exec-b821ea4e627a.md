# Burn execution exec-b821ea4e627a

- ts: 2026-10-08T20:41:57Z
- lane: nvidia
- task_id: task-f7a94e4f100a
- kind: testgen_rs (round 7)
- objective: generate 6 unit tests for hash_record in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: cd53f0b7413767ae
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15826
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-b821ea4e627a"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-b821ea4e627a.txt

## Output excerpt

#[cfg(test)]
mod tests_hash_record {
    use super::*;
    use serde_json::json;
    use std::collections::Map;

    #[test]
    fn hash_empty_object() {
        let v = json!({});
        let hash = hash_record(&v).expect("hashing empty object should succeed");
        assert_eq!(hash.len(), 64);
        assert!(hash.chars().all(|c| c.is_ascii_hexdigit()));
    }

    #[test]
    fn hash_nested_structure() {
        let v = json!({
            "a": [1, 2, {"c": 3}],
            "b": {"x": null, "y": false}
        });
        let hash1 = hash_record(&v).expect("hash should succeed");
        let hash2 = hash_record(&v).expect("hash should succeed");
        assert_eq!(hash1, hash2);
        let v2 = json!({
            "b": {"y": false, "x": null},
            "a": [1, 2, {"c": 3}]
        });
        assert_eq!(hash_record(&v).unwrap(), hash_record(&v2).unwrap());
    }

    #[test]
    fn hash_large_integer_bounds() {
        let v = json!({"max": i64::MAX, "min": i64::MIN});
        let hash = hash_record(&v).expect("hashing large ints should succeed");
        assert_eq!(hash.len(), 64);
    }

    #[test]
    fn hash_rejects_floats() {
        let v = json!({"pi": 3.14});
        assert!(hash_record(&v).is_err());
    }

    #[test]
    fn hash_rejects_non_integral_number() {
        let v = json!({"bad": 1.5});
        assert!(hash_record(&v).is_err());
    }

    #[test]
    fn adversarial_large_array() {
        let v = json!({ "data": (0..10_000).map(|i| json!(i)).collect::<Vec<_>>() });
        let hash = hash_record(&v).expect("hashing large array should succeed");
        assert_eq!(hash.len(), 64);
    }
}
