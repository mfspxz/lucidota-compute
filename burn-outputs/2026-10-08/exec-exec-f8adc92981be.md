# Burn execution exec-f8adc92981be

- ts: 2026-10-08T20:29:04Z
- lane: nvidia
- task_id: task-f7731df5bc01
- kind: testgen_rs (round 3)
- objective: generate 6 unit tests for canonical_value in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 24ba6a1cb38caffa
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19814
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-f8adc92981be"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-f8adc92981be.txt

## Output excerpt

#[cfg(test)]
mod tests_canonical_value {
    use super::*;
    use serde_json::json;

    #[test]
    fn empty_object() {
        let v = json!({});
        assert_eq!(canonical_value(&v).unwrap(), json!({}));
    }

    #[test]
    fn empty_array() {
        let v = json!([]);
        assert_eq!(canonical_value(&v).unwrap(), json!([]));
    }

    #[test]
    fn nested_sorting_preserves_array_order() {
        let v = json!({"c": [{"z":1,"a":2}, {"b":3}], "a": 0});
        let expected = json!({"a":0, "c":[{"a":2,"z":1},{"b":3}]});
        assert_eq!(canonical_value(&v).unwrap(), expected);
    }

    #[test]
    fn rejects_float() {
        let v = json!({"x":1.5});
        assert!(canonical_value(&v).is_err());
    }

    #[test]
    fn rejects_f64_number() {
        let v = json!({"x":1.0});
        assert!(canonical_value(&v).is_err());
    }

    #[test]
    fn adversarial_deep_nesting() {
        let mut v = json!(null);
        for _ in 0..1000 {
            v = json!({ "k": v });
        }
        assert!(canonical_value(&v).is_ok());
    }
}
