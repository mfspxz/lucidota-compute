# Burn execution exec-7d73c5d672cc

- ts: 2026-10-08T21:06:49Z
- lane: nvidia
- task_id: task-f90614387e96
- kind: testgen_rs (round 14)
- objective: generate 6 unit tests for floats_rejected in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 540625bd1673fa24
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 54700
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-7d73c5d672cc"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-7d73c5d672cc.txt

## Output excerpt

#[cfg(test)]
mod tests_floats_rejected {
    use super::*;

    #[test]
    fn test_integer_ok() { assert!(canonical(&json!(42)).is_ok()); }
    #[test]
    fn test_zero_ok() { assert!(canonical(&json!(0)).is_ok()); }
    #[test]
    fn test_negative_int_ok() { assert!(canonical(&json!(-100)).is_ok()); }

    #[test]
    fn test_float_rejected() { assert!(canonical(&json!(1.5)).is_err()); }
    #[test]
    fn test_nan_rejected() { assert!(canonical(&json!(f64::NAN)).is_err()); }

    #[test]
    fn test_adversarial_deep_nesting() {
        let mut v = json!(0);
        for _ in 0..10_000 {
            v = json!({"a": v});
        }
        let _ = canonical(&v); // should not panic
    }
}
