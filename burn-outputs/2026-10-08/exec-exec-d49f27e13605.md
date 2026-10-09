# Burn execution exec-d49f27e13605

- ts: 2026-10-08T20:33:34Z
- lane: nvidia
- task_id: task-f7cca591e98f
- kind: testgen_rs (round 4)
- objective: generate 6 unit tests for canonical_value in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: becf28b19def4050
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 17272
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-d49f27e13605"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-d49f27e13605.txt

## Output excerpt

#[cfg(test)]
mod tests_canonical_value {
    use super::*;
    use serde_json::json;

    #[test]
    fn empty_object_remains_empty() {
        let v = json!({});
        assert_eq!(canonical_value(&v).unwrap(), v);
    }

    #[test]
    fn already_sorted_keys_preserved() {
        let v = json!({"a":1,"b":{"c":2,"d":3}});
        assert_eq!(canonical_value(&v).unwrap(), v);
    }

    #[test]
    fn deep_nested_mixed_structure_sorted() {
        let v = json!({
            "z": [9,8,{"y":2,"a":1}],
            "a": {"b":3,"c":4},
            "m": {}
        });
        let expected = json!({
            "a": {"b":3,"c":4},
            "m": {},
            "z": [9,8,{"a":1,"y":2}]
        });
        assert_eq!(canonical_value(&v).unwrap(), expected);
    }

    #[test]
    fn float_is_rejected() {
        let v = json!({"x":1.5});
        assert!(canonical_value(&v).is_err());
    }

    #[test]
    fn nan_and_inf_are_rejected() {
        let v_nan = json!({"x":f64::NAN});
        let v_inf = json!({"x":f64::INFINITY});
        assert!(canonical_value(&v_nan).is_err());
        assert!(canonical_value(&v_inf).is_err());
    }

    #[test]
    fn adversarial_input_does_not_mutate_original() {
        let mut original = json!({
            "k": [1,{"z":2,"a":3}],
            "a": {"b":4}
        });
        let clone = original.clone();
        let _ = canonical_value(&original);
        assert_eq!(original, clone);
    }
}
