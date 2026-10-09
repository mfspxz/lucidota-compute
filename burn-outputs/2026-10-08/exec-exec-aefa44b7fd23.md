# Burn execution exec-aefa44b7fd23

- ts: 2026-10-08T20:39:53Z
- lane: nvidia
- task_id: task-eb6fbb79848a
- kind: testgen_rs (round 6)
- objective: generate 6 unit tests for canonical_value in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: a0382bf966bfb94f
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 8479
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-aefa44b7fd23"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-aefa44b7fd23.txt

## Output excerpt

#[cfg(test)]
mod tests_canonical_value {
    use super::*;
    use serde_json::{json, Value};

    #[test]
    fn test_object_sorted_keys() {
        let v = json!({"c": 3, "a": 1, "b": 2});
        let expected = json!({"a": 1, "b": 2, "c": 3});
        assert_eq!(canonical_value(&v).unwrap(), expected);
    }

    #[test]
    fn test_array_preserves_order() {
        let v = json!([{"z": 9}, {"a": 1}, {"m": 13}]);
        let expected = json!([{"z": 9}, {"a": 1}, {"m": 13}]);
        assert_eq!(canonical_value(&v).unwrap(), expected);
    }

    #[test]
    fn test_number_int_allowed() {
        let v = json!(42);
        assert_eq!(canonical_value(&v).unwrap(), v);
    }

    #[test]
    fn test_float_rejected() {
        let v = json!(3.14);
        assert!(canonical_value(&v).is_err());
    }

    #[test]
    fn test_nested_error_propagation() {
        let v = json!({"ok": 1, "bad": {"inner": 2.5}});
        assert!(canonical_value(&v).is_err());
    }

    #[test]
    fn test_adversarial_deep_recursion() {
        let mut v = json!(0);
        for _ in 0..200 {
            v = json!({"x": v});
        }
        assert!(canonical_value(&v).is_ok());
    }
}
