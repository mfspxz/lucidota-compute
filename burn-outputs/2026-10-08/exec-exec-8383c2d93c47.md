# Burn execution exec-8383c2d93c47

- ts: 2026-10-08T20:19:21Z
- lane: nvidia
- task_id: task-5d898d112d5b
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for canonical_value in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: f7f82a8c607ec67d
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 16719
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-8383c2d93c47"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-8383c2d93c47.txt

## Output excerpt

#[cfg(test)]
mod tests_canonical_value {
    use super::*;
    use serde_json::json;

    #[test]
    fn empty_object_remains_empty() {
        let v = json!({});
        assert_eq!(canonical_value(&v).unwrap(), json!({}));
    }

    #[test]
    fn nested_object_sorted_and_preserves_types() {
        let v = json!({
            "z": 1,
            "a": {
                "y": true,
                "b": "hello",
                "x": null
            },
            "m": [5, 2]
        });
        let expected = json!({
            "a": {
                "b": "hello",
                "x": null,
                "y": true
            },
            "m": [5, 2],
            "z": 1
        });
        assert_eq!(canonical_value(&v).unwrap(), expected);
    }

    #[test]
    fn array_order_preserved() {
        let v = json!([{"c":3,"a":1}, null, false, 42]);
        let expected = json!([{"a":1,"c":3}, null, false, 42]);
        assert_eq!(canonical_value(&v).unwrap(), expected);
    }

    #[test]
    fn top_level_float_is_rejected() {
        let v = json!(3.14);
        assert!(canonical_value(&v).is_err());
    }

    #[test]
    fn nested_float_is_rejected() {
        let v = json!({"good": 1, "bad": [2.0, 3]});
        assert!(canonical_value(&v).is_err());
    }

    #[test]
    fn adversarial_deep_nesting_does_not_panic() {
        let mut v = json!(null);
        for _ in 0..200 {
            v = json!({"level": v});
        }
        let res = canonical_value(&v).expect("canonical_value should not error on deep nesting");
        assert_eq!(
            res.get("level")
                .and_then(|v| v.as_object().unwrap().get("level")),
            Some(&json!(null))
        );
    }
}
