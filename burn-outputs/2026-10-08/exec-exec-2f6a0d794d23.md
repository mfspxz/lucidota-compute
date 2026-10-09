# Burn execution exec-2f6a0d794d23

- ts: 2026-10-08T20:52:59Z
- lane: nvidia
- task_id: task-b605bfe3e63a
- kind: testgen_rs (round 10)
- objective: generate 6 unit tests for hash_record in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: de2839dd7314c1d5
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 16958
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-2f6a0d794d23"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-2f6a0d794d23.txt

## Output excerpt

#[cfg(test)]
mod tests_hash_record {
    use super::*;
    use serde_json::json;
    use std::panic::catch_unwind;

    #[test]
    fn hash_empty_object() {
        let v = json!({});
        let h1 = hash_record(&v).expect("hash empty object");
        let h2 = hash_record(&v).expect("hash empty object second");
        assert_eq!(h1, h2);
    }

    #[test]
    fn hash_null() {
        let v = json!(null);
        let h = hash_record(&v).expect("hash null");
        assert_eq!(h, hash_record(&v).unwrap());
    }

    #[test]
    fn hash_array_mixed() {
        let v = json!([1, "foo", true, null, [], {}]);
        let h = hash_record(&v).expect("hash array");
        assert_eq!(h, hash_record(&v).unwrap());
    }

    #[test]
    fn hash_record_err_on_float() {
        let v = json!({"x": 1.5});
        assert!(hash_record(&v).is_err());
    }

    #[test]
    fn hash_record_err_on_scientific_notation() {
        let v = json!({"x": 1e2});
        assert!(hash_record(&v).is_err());
    }

    #[test]
    fn hash_record_adversarial_deep_nesting_no_panic() {
        let mut v = serde_json::Value::Null;
        for _ in 0..10_000usize {
            v = serde_json::json!([v]);
        }
        let result = catch_unwind(|| hash_record(&v));
        assert!(result.is.ok(), "hash_record panicked on deep nesting");
        let _ = result.expect("hash_record returned Err");
    }
}
