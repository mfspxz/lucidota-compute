# Burn execution exec-95b6f778eb3b

- ts: 2026-10-08T20:59:33Z
- lane: nvidia
- task_id: task-7676f0e261bd
- kind: testgen_rs (round 12)
- objective: generate 6 unit tests for floats_rejected in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: c2c8b87b281adcb2
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14711
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-95b6f778eb3b"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-95b6f778eb3b.txt

## Output excerpt

#[cfg(test)]
mod tests_floats_rejected {
    use super::*;
    use serde_json::json;

    #[test]
    fn canonical_accepts_integers() {
        assert!(canonical(&json!({"x": 42})).is_ok());
    }

    #[test]
    fn canonical_accepts_booleans_and_null() {
        assert!(canonical(&json!({"a": true, "b": false, "c": null})).is_ok());
    }

    #[test]
    fn canonical_accepts_nested_without_floats() {
        let v = json!({"obj": {"inner": [1, 2, 3]}, "arr": [{"k": "v"}]});
        assert!(canonical(&v).is_ok());
    }

    #[test]
    fn canonical_rejects_float_values() {
        assert!(canonical(&json!({"x": 1.5})).is_err());
    }

    #[test]
    fn canonical_rejects_nan_and_inf() {
        assert!(canonical(&json!({"x": f64::NAN})).is_err());
        assert!(canonical(&json!({"x": f64::INFINITY})).is_err());
        assert!(canonical(&json!({"x": f64::NEG_INFINITY})).is_err());
    }

    #[test]
    fn adversarial_deep_float_in_array() {
        let v = json!({
            "data": [
                [1, 2, 3],
                [4, 5, 6.7],
                [8, 9]
            ]
        });
        assert!(canonical(&v).is_err());
    }
}
