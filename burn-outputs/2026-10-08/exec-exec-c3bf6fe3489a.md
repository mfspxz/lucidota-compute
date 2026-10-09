# Burn execution exec-c3bf6fe3489a

- ts: 2026-10-08T20:42:10Z
- lane: nvidia
- task_id: task-5cbc31cf952e
- kind: testgen_rs (round 7)
- objective: generate 6 unit tests for floats_rejected in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: a4d79e81c0dedb4f
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 24947
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-c3bf6fe3489a"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-c3bf6fe3489a.txt

## Output excerpt

#[cfg(test)]
mod tests_floats_rejected {
    use super::*;
    use serde_json::json;

    #[test]
    fn floats_rejected_passes_on_float() {
        // Happy‑path: the existing helper should not panic when a float is present.
        floats_rejected();
    }

    #[test]
    fn float_zero_is_rejected() {
        // Boundary test: zero (including negative zero) must be rejected.
        assert!(canonical(&json!({"x": 0.0})).is_err());
        assert!(canonical(&json!({"x": -0.0})).is_err());
    }

    #[test]
    fn float_extremes_are_rejected() {
        // Boundary test: largest and smallest normal finite floats must be rejected.
        assert!(canonical(&json!({"x": f64::MAX})).is_err());
        assert!(canonical(&json!({"x": f64::MIN_POSITIVE})).is_err());
    }

    #[test]
    fn integer_is_accepted() {
        // Error‑path: integral numbers should canonicalise successfully.
        assert!(canonical(&json!({"x": 42})).is_ok());
        assert!(canonical(&json!({"x": -7})).is_ok());
    }

    #[test]
    fn non_numeric_is_accepted() {
        // Error‑path: strings, booleans and null should canonicalise successfully.
        assert!(canonical(&json!({"x": "text"})).is_ok());
        assert!(canonical(&json!({"x": true})).is_ok());
        assert!(canonical(&json!({"x": null})).is_ok());
    }

    #[test]
    fn adversarial_nan_must_be_rejected() {
        // Adversarial test: a hostile NaN value must be rejected; if not,
        // the assertion fails and the test panics, revealing the defect.
        assert!(
            canonical(&json!({"x": f64::NAN})).is_err(),
            "NaN should be rejected by canonicalisation"
        );
    }
}
