# Burn execution exec-5a54a989a031

- ts: 2026-10-08T20:11:44Z
- lane: nvidia
- task_id: task-4c51f806ed1f
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for canonical_value in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 5426232810d702e8
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18855
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-5a54a989a031"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-5a54a989a031.txt

## Output excerpt

#[cfg(test)]
mod tests_canonical_value {
    use super::*;
    use serde_json::json;

    #[test]
    fn canonical_empty_object() {
        let input = json!({});
        let expected = json!({});
        assert_eq!(canonical_value(&input).unwrap(), expected);
    }

    #[test]
    fn canonical_nested_sorted_objects_preserve_array_order() {
        let input = json!({
            "z": 1,
            "a": {
                "y": 2,
                "b": 3
            },
            "arr": [
                {"c": 1, "b": 2},
                {"d": 3}
            ]
        });
        let expected = json!({
            "a": {
                "b": 3,
                "y": 2
            },
            "arr": [
                {"b": 2, "c": 1},
                {"d": 3}
            ],
            "z": 1
        });
        assert_eq!(canonical_value(&input).unwrap(), expected);
    }

    #[test]
    fn canonical_primitives_unchanged() {
        let input = json!({
            "null": null,
            "bool": true,
            "num": 42,
            "str": "hello\\nworld",
            "empty_str": ""
        });
        let expected = json!({
            "null": null,
            "bool": true,
            "num": 42,
            "str": "hello\\nworld",
            "empty_str": ""
        });
        assert_eq!(canonical_value(&input).unwrap(), expected);
    }

    #[test]
    fn canonical_rejects_float_number() {
        let input = json!({"x": 1.5});
        assert!(canonical_value(&input).is_err());
    }

    #[test]
    fn canonical_rejects_float_in_nested_structure() {
        let input = json!({"a": {"b": 2.0}});
        assert!(canonical_value(&input).is_err());
    }

    #[test]
    fn canonical_adversarial_deep_nesting_does_not_panic() {
        let depth = 1000;
        let mut value = json!(0);
        for _ in 0..depth {
            value = json!([value]);
        }
        // Should return Ok(Value::Array(...)) without exhausting the stack.
        let result = canonical_value(&value);
        assert!(result.is_ok());
    }
}
