# Burn execution exec-2f2cd2bd449e

- ts: 2026-10-08T20:32:28Z
- lane: nvidia
- task_id: task-0cbeb708aef8
- kind: testgen_rs (round 4)
- objective: generate 6 unit tests for canonical_any in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 37a80d06bd4942ad
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 31183
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-2f2cd2bd449e"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-2f2cd2bd449e.txt

## Output excerpt

#[cfg(test)]
mod tests_canonical_any {
    use super::*;
    use serde_json::json;

    #[test]
    fn empty_object() {
        let v = json!({});
        assert_eq!(canonical_any(&v).unwrap(), "{}");
    }

    #[test]
    fn array_order_preserved() {
        let v = json!([{"z":1,"a":2}, {"b":3}]);
        let expected = r#"[{"a":2,"z":1},{"b":3}]"#;
        assert_eq!(canonical_any(&v).unwrap(), expected);
    }

    #[test]
    fn large_integer_bounds() {
        let big = 100_000_000_000_000_000_000u64;
        let v = json!({ "big": big });
        assert_eq!(canonical_any(&v).unwrap(), r#"{"big":100000000000000000000}"#);
    }

    #[test]
    fn float_rejected() {
        assert!(canonical_any(&json!({ "x": 1.0 })).is_err());
        assert!(canonical_any(&json!({ "y": 3.14 })).is_err());
    }

    #[test]
    fn null_and_bool_handled() {
        let v = json!({ "null": null, "true": true, "false": false, "num": 42 });
        let expected = r#"{"false":true,"null":null,"num":42,"true":true}"#;
        assert_eq!(canonical_any(&v).unwrap(), expected);
    }

    #[test]
    fn adversarial_deep_nesting() {
        let mut v = json!(null);
        for _ in 0..100 {
            v = json!({ "level": v });
        }
        assert!(canonical_any(&v).is_ok());
    }
}
