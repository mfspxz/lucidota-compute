# Burn execution exec-5f02a546d0dd

- ts: 2026-10-08T20:45:12Z
- lane: nvidia
- task_id: task-5b9222a65f31
- kind: testgen_rs (round 8)
- objective: generate 6 unit tests for hash_record in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 6b84e6bc7c3189b2
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14333
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-5f02a546d0dd"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-5f02a546d0dd.txt

## Output excerpt

#[cfg(test)]
mod tests_hash_record {
    use super::*;
    use serde_json::json;

    #[test]
    fn hash_simple_object() {
        let v = json!({ "a": 1, "b": 2 });
        let h1 = hash_record(&v).expect("hash ok");
        let h2 = hash_record(&v).expect("hash ok");
        assert_eq!(h1, h2);
        let canon = canonical(&v).expect("canonical ok");
        assert_eq!(canon, r#"{"a":1,"b":2}"#);
    }

    #[test]
    fn hash_nested_with_array() {
        let v = json!({ "x": [1,2,3], "y": { "z": 0 } });
        let h = hash_record(&v).expect("hash ok");
        assert_eq!(h, hash_record(&v).expect("hash ok"));
        let canon = canonical(&v).expect("canonical ok");
        assert_eq!(canon, r#"{"x":[1,2,3],"y":{"z":0}}"#);
    }

    #[test]
    fn hash_empty_object() {
        let v = json!({});
        let h = hash_record(&v).expect("hash ok");
        assert_eq!(h, hash_record(&v).expect("hash ok"));
        let canon = canonical(&v).expect("canonical ok");
        assert_eq!(canon, r#"{}"#);
    }

    #[test]
    fn hash_rejects_float() {
        let v = json!({ "pi": 3.14 });
        assert!(hash_record(&v).is_err());
    }

    #[test]
    fn hash_propagates_canonical_error() {
        let v = json!({ "bad": 2.5 });
        let err = hash_record(&v).unwrap_err();
        let canon_err = canonical(&v).unwrap_err();
        assert_eq!(err, canon_err);
    }

    #[test]
    fn hash_resists_large_input() {
        let big_str = "x".repeat(1_000_000);
        let v = json!({ "data": big_str });
        let h = hash_record(&v).expect("hash ok for large input");
        assert_eq!(h, hash_record(&v).expect("hash ok"));
        assert_eq!(h.len(), 64);
        assert!(h.chars().all(|c| c.is_ascii_hexdigit()));
    }
}
