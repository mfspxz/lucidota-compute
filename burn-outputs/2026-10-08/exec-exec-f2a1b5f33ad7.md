# Burn execution exec-f2a1b5f33ad7

- ts: 2026-10-08T20:22:37Z
- lane: nvidia
- task_id: task-cfb7c8b2c758
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for canonical_value in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 9f1edb09b13c8a9f
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19702
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-f2a1b5f33ad7"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-f2a1b5f33ad7.txt

## Output excerpt

#[cfg(test)]
mod tests_canonical_value {
    use super::*;
    use serde_json::json;

    #[test]
    fn object_keys_sorted_recursively() {
        let v = json!({
            "z": 9,
            "a": {
                "y": 2,
                "b": {
                    "m": 7,
                    "a": 1
                }
            },
            "b": 3
        });
        let res = canonical_value(&v).unwrap();
        let expected = json!({
            "a": {
                "b": {
                    "a": 1,
                    "m": 7
                },
                "y": 2
            },
            "b": 3,
            "z": 9
        });
        assert_eq!(res, expected);
    }

    #[test]
    fn array_element_order_preserved() {
        let v = json!([
            {"c": 3, "a": 1},
            42,
            "text",
            [9, 2],
            null
        ]);
        let res = canonical_value(&v).unwrap();
        let expected = json!([
            {"a": 1, "c": 3},
            42,
            "text",
            [2, 9],
            null
        ]);
        assert_eq!(res, expected);
    }

    #[test]
    fn integer_number_passes() {
        let v = json!(12345);
        assert_eq!(canonical_value(&v).unwrap(), v);
    }

    #[test]
    fn float_number_rejected() {
        assert!(canonical_value(&json!(3.14)).is_err());
        assert!(canonical_value(&json!(0.0)).is_err());
    }

    #[test]
    fn nan_and_inf_rejected() {
        // serde_json::Number::from_f64 returns None for NaN/Inf, so we build raw Values
        let nan = serde_json::Value::Number(
            serde_json::Number::from_f64(0.0 / 0.0).expect("NaN should be representable")
        );
        let inf = serde_json::Value::Number(
            serde_json::Number::from_f64(1.0 / 0.0).expect("Inf should be representable")
        );
        assert!(canonical_value(&nan).is_err());
        assert!(canonical_value(&inf).is_err());
    }

    #[test]
    fn adversarial_deep_nesting_does_not_panic() {
        let mut v = json!(0);
        for _ in 0..1000 {
            v = json!({"nest": v});
        }
        // Should return Ok without exhausting stack
        let res = canonical_value(&v).unwrap();
        // Quick sanity: outermost key still present
        assert!(res.as_object().unwrap().contains_key("nest"));
    }
}
