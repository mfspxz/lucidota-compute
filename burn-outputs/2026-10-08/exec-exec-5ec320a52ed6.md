# Burn execution exec-5ec320a52ed6

- ts: 2026-10-08T20:48:31Z
- lane: nvidia
- task_id: task-e17c76c59eae
- kind: testgen_rs (round 9)
- objective: generate 6 unit tests for hash_record in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: da844bbd048b941e
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 20968
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-5ec320a52ed6"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-5ec320a52ed6.txt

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
    }

    #[test]
    fn hash_nested_with_array() {
        let v = json!({"arr": [1, 2, 3], "b": null, "c": "text"});
        let h = hash_record(&v).expect("hash ok");
        assert_eq!(h, hash_record(&v).expect("hash ok"));
    }

    #[test]
    fn hash_empty_object() {
        let v = json!({});
        let h = hash_record(&v).expect("hash ok");
        assert_eq!(h, hash_record(&v).expect("hash ok"));
    }

    #[test]
    fn hash_rejects_float() {
        let v = json!({"x": 1.5});
        assert!(hash_record(&v).is_err());
    }

    #[test]
    fn hash_rejects_top_level_number() {
        let v = json!(42);
        assert!(hash_record(&v).is_err());
    }

    #[test]
    fn hash_handles_large_array() {
        let v = json!({ "big": (0..10_000).collect::<Vec<_>>() });
        assert!(hash_record(&v).is_ok());
    }
}
