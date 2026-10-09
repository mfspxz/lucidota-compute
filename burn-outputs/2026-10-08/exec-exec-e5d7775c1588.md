# Burn execution exec-e5d7775c1588

- ts: 2026-10-08T20:20:44Z
- lane: nvidia
- task_id: task-d1e530e900fb
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for hash_record in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: b770d53b892d82b8
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 20415
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-e5d7775c1588"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-e5d7775c1588.txt

## Output excerpt

#[cfg(test)]
mod tests_hash_record {
    use super::*;
    use serde_json::json;

    #[test]
    fn hash_record_simple_object() {
        let v = json!({"a": 1, "b": 2});
        let h1 = hash_record(&v).expect("hash ok");
        let h2 = hash_record(&v).expect("hash ok");
        assert_eq!(h1, h2);
    }

    #[test]
    fn hash_record_nested() {
        let v = json!({"x": {"y": [1, 2, 3]}, "z": null});
        let h = hash_record(&v).expect("hash ok");
        let h2 = hash_record(&v).expect("hash ok");
        assert_eq!(h, h2);
    }

    #[test]
    fn hash_record_empty() {
        let v = json!({});
        let h = hash_record(&v).expect("hash ok");
        let h2 = hash_record(&v).expect("hash ok");
        assert_eq!(h, h2);
        let v2 = json!([]);
        let h3 = hash_record(&v2).expect("hash ok");
        let h4 = hash_record(&v2).expect("hash ok");
        assert_eq!(h3, h4);
    }

    #[test]
    fn hash_record_error_float() {
        let v = json!({"num": 3.14});
        assert!(hash_record(&v).is_err());
    }

    #[test]
    fn hash_record_error_float_in_array() {
        let v = json!([1, 2.0, 3]);
        assert!(hash_record(&v).is_err());
    }

    #[test]
    fn hash_record_adversarial_null_byte_key() {
        let v = json!({ "\u0000": "value" });
        let h = hash_record(&v).expect("hash ok with null byte key");
        let h2 = hash_record(&v).expect("hash ok");
        assert_eq!(h, h2);
    }
}
