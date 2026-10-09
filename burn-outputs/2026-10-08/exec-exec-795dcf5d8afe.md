# Burn execution exec-795dcf5d8afe

- ts: 2026-10-08T20:46:36Z
- lane: nvidia
- task_id: task-35301ab7d4a1
- kind: testgen_rs (round 8)
- objective: generate 6 unit tests for floats_rejected in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 0677c00c36f52277
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18347
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-795dcf5d8afe"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-795dcf5d8afe.txt

## Output excerpt

#[cfg(test)]
mod tests_floats_rejected {
    use super::*;
    use serde_json::json;

    #[test]
    fn accepts_integer() { assert!(canonical(&json!({"x": 42})).is_ok()); }
    #[test]
    fn accepts_boolean() { assert!(canonical(&json!({"x": true})).is_ok()); }
    #[test]
    fn accepts_string() { assert!(canonical(&json!({"x": "hello"})).is_ok()); }

    #[test]
    fn rejects_nan() { assert!(canonical(&json!({"x": f64::NAN})).is_err()); }
    #[test]
    fn rejects_regular_float() { assert!(canonical(&json!({"x": 1.5})).is_err()); }

    #[test]
    fn adversarial_deep_nesting_with_float() {
        let mut leaf = json!(3.14);
        for _ in 0..100 {
            leaf = json!({"k": leaf});
        }
        assert!(canonical(&leaf).is_err());
    }
}
