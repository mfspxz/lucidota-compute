# Burn execution exec-39d7ac0644c6

- ts: 2026-10-08T20:54:55Z
- lane: nvidia
- task_id: task-9078fb4a2114
- kind: testgen_rs (round 11)
- objective: generate 6 unit tests for floats_rejected in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: ba7d0ff31c5bc45f
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 12892
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-39d7ac0644c6"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-39d7ac0644c6.txt

## Output excerpt

#[cfg(test)]
mod tests_floats_rejected {
    use super::*;
    use serde_json::json;

    #[test]
    fn canonical_accepts_integer() {
        assert!(canonical(&json!({"x": 42})).is_ok());
    }

    #[test]
    fn canonical_accepts_zero() {
        assert!(canonical(&json!({"x": 0})).is_ok());
    }

    #[test]
    fn canonical_accepts_negative_integer() {
        assert!(canonical(&json!({"x": -7})).is_ok());
    }

    #[test]
    fn canonical_rejects_float() {
        assert!(canonical(&json!({"x": 1.5})).is_err());
    }

    #[test]
    fn canonical_rejects_float_in_array() {
        assert!(canonical(&json!({"arr": [1.5]})).is_err());
    }

    #[test]
    fn canonical_rejects_top_level_float_hostile() {
        // Simulate a hostile caller passing a bare float as the JSON value.
        assert!(canonical(&json!(3.14)).is_err());
    }
}
