# Burn execution exec-8eb28c095d06

- ts: 2026-10-08T20:37:22Z
- lane: nvidia
- task_id: task-9fbcc0c142c0
- kind: testgen_rs (round 5)
- objective: generate 6 unit tests for hash_record in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 232fd9b574ac9784
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 49369
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-8eb28c095d06"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-8eb28c095d06.txt

## Output excerpt

#[cfg(test)]
mod tests_hash_record {
    use super::*;
    use serde_json::{json, Value};

    #[test]
    fn hash_empty_object() {
        let v = json!({});
        let h = hash_record(&v).expect("hash should succeed");
        assert_eq!(h.len(), 64); // deterministic check: hash length 64 hex chars
        assert_eq!(h, hash_record(&v).expect("stable"));
    }

    #[test]
    fn hash_nested_array_object() {
        let v = json!({"a": [[1,2], {"b":3}]});
        let h = hash_record(&v).expect("hash should succeed");
        assert_eq!(h.len(), 64);
        assert_eq!(h, hash_record(&v).expect("stable"));
    }

    #[test]
    fn hash_large_integer() {
        let v = json!({"big": 9223372036854775807i64});
        let h = hash_record(&v).expect("hash should succeed");
        assert_eq!(h.len(), 64);
        assert_eq!(h, hash_record(&v).expect("stable"));
    }

    #[test]
    fn hash_rejects_float_nested() {
        let v = json!({"x": {"y": 1.5}});
        assert!(hash_record(&v).is_err()); // deterministic check: error returned
    }

    #[test]
    fn hash_rejects_float_top() {
        let v = json!({"x": 1.5});
        assert!(hash_record(&v).is_err());
    }

    #[test]
    fn hash_adversarial_deep_nesting() {
        let mut v = Value::Null;
        for _ in 0..1000 {
            v = Value::Array(vec![v]);
        }
        let h = hash_record(&v).expect("hash should succeed even for deep nesting");
        assert_eq!(h.len(), 64); // deterministic check: hash length
        assert_eq!(h, hash_record(&v).expect("stable"));
    }
}
