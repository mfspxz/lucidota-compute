# Burn execution exec-8cb5d59b7621

- ts: 2026-10-08T20:51:48Z
- lane: nvidia
- task_id: task-2bcc9c1065c1
- kind: testgen_rs (round 10)
- objective: generate 6 unit tests for floats_rejected in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 031d6c986cee17d4
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 20598
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-8cb5d59b7621"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-8cb5d59b7621.txt

## Output excerpt

#[cfg(test)]
mod tests_floats_rejected {
    use super::*;
    use serde_json::json;

    #[test]
    fn ints_accepted() {
        assert!(canonical(&json!(42)).is_ok());
    }

    #[test]
    fn zero_int_accepted() {
        assert!(canonical(&json!(0)).is_ok());
    }

    #[test]
    fn large_int_accepted() {
        assert!(canonical(&json!(std::i64::MAX)).is_ok());
    }

    #[test]
    fn floats_rejected() {
        assert!(canonical(&json!(1.5)).is_err());
        assert!(canonical(&json!(0.0)).is_err());
        assert!(canonical(&json!(-2.5)).is_err());
    }

    #[test]
    fn mixed_float_int_in_object_rejected() {
        assert!(canonical(&json!({"a": 1, "b": 2.5})).is_err());
    }

    #[test]
    fn adversarial_deep_nesting() {
        let mut v = json!({});
        let mut cur = &mut v;
        for _ in 0..10_000 {
            if let serde_json::Value::Object(map) = cur {
                map.insert("x".to_string(), json!({}));
                cur = map.get_mut("x").unwrap();
            } else {
                panic!("expected object");
            }
        }
        let _ = canonical(&v);
    }
}
