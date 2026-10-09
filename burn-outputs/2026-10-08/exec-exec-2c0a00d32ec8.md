# Burn execution exec-2c0a00d32ec8

- ts: 2026-10-08T20:27:14Z
- lane: nvidia
- task_id: task-95d083c02993
- kind: testgen_rs (round 2)
- objective: generate 6 unit tests for hash_record in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 3654d410cf6d189e
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 23160
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-2c0a00d32ec8"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-2c0a00d32ec8.txt

## Output excerpt

#[cfg(test)]
mod tests_hash_record {
    use super::*;
    use serde_json::json;

    #[test]
    fn hash_simple_object() {
        let v = json!({"a": 1});
        let h1 = hash_record(&v).expect("hash ok");
        let h2 = hash_record(&v).expect("hash ok");
        assert_eq!(h1, h2);
        assert_eq!(h1.len(), 64);
    }

    #[test]
    fn hash_nested_and_array() {
        let v = json!({"b": [1, {"x": 2}], "a": null});
        let h = hash_record(&v).expect("hash ok");
        assert_eq!(h.len(), 64);
    }

    #[test]
    fn hash_empty() {
        let v = json!({});
        let h = hash_record(&v).expect("hash ok");
        assert_eq!(h, hash_record(&v).expect("hash ok"));
    }

    #[test]
    fn error_float() {
        let v = json!({"x": 1.5});
        assert!(hash_record(&v).is_err());
    }

    #[test]
    fn error_fractional_number() {
        let v = json!({"y": 2.0});
        assert!(hash_record(&v).is_err());
    }

    #[test]
    fn adversarial_deep_nesting() {
        let mut v = serde_json::Value::Null;
        for _ in 0..1000 {
            v = serde_json::json!({"level": v});
        }
        let h = hash_record(&v).expect("hash ok for deep nesting");
        assert_eq!(h.len(), 64);
    }
}
