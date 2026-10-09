# Burn execution exec-93dcfc949928

- ts: 2026-10-08T20:58:25Z
- lane: nvidia
- task_id: task-39cf949393ec
- kind: testgen_rs (round 12)
- objective: generate 6 unit tests for hash_record in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: d5cf791bae123ac6
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 28512
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-93dcfc949928"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-93dcfc949928.txt

## Output excerpt

#[cfg(test)]
mod tests_hash_record {
    use super::*;
    use serde_json::json;

    #[test]
    fn hash_empty_object() {
        let v = json!({});
        let h = hash_record(&v).unwrap();
        assert_eq!(h.len(), 64);
    }

    #[test]
    fn hash_nested_mixed() {
        let v = json!({"arr":[1,2,{"x":null}],"bool":true,"str":"hello"});
        let h = hash_record(&v).unwrap();
        assert_eq!(h.len(), 64);
    }

    #[test]
    fn hash_unicode() {
        let v = json!({"emoji":"😀🚀","café":"🥐"});
        let h = hash_record(&v).unwrap();
        assert_eq!(h.len(), 64);
    }

    #[test]
    fn hash_error_on_float() {
        let v = json!({"pi":3.14});
        assert!(hash_record(&v).is_err());
    }

    #[test]
    fn hash_error_on_float_zero() {
        let v = json!({"zero":0.0});
        assert!(hash_record(&v).is_err());
    }

    #[test]
    fn adversarial_large_input() {
        let big_str = "a".repeat(10_000);
        let v = json!({"data": big_str});
        let h = hash_record(&v).unwrap();
        assert_eq!(h.len(), 64);
    }
}
