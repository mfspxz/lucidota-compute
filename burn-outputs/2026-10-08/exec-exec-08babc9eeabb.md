# Burn execution exec-08babc9eeabb

- ts: 2026-10-08T20:36:48Z
- lane: nvidia
- task_id: task-fac731471093
- kind: testgen_rs (round 5)
- objective: generate 6 unit tests for canonical in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 869a018df88e9797
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19549
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-08babc9eeabb"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-08babc9eeabb.txt

## Output excerpt

#[cfg(test)]
mod tests_canonical {
    use super::*;
    use serde_json::json;

    #[test]
    fn empty_object() {
        let v = json!({});
        assert_eq!(canonical(&v).unwrap(), r#"{}"#);
    }

    #[test]
    fn nested_array_and_object_sorting() {
        let v = json!({
            "c": [3, 1, 2],
            "a": {"z": 9, "m": 5},
            "b": null
        });
        assert_eq!(
            canonical(&v).unwrap(),
            r#"{"a":{"m":5,"z":9},"b":null,"c":[3,1,2]}"#
        );
    }

    #[test]
    fn boundary_i64_max() {
        let v = json!({"big": 9_223_372_036_854_775_807});
        assert_eq!(canonical(&v).unwrap(), r#"{"big":9223372036854775807}"#);
    }

    #[test]
    fn error_top_level_not_object() {
        let v = json!([1, 2, 3]);
        assert!(canonical(&v).is_err());
    }

    #[test]
    fn error_nested_float() {
        let v = json!({"ok": 1, "bad": [2.0, 3]});
        assert!(canonical(&v).is_err());
    }

    #[test]
    fn adversarial_empty_key_and_unicode() {
        let v = json!({
            "": 0,
            "🔥": 1,
            "a": 2
        });
        assert_eq!(
            canonical(&v).unwrap(),
            r#"{"":0,"🔥":1,"a":2}"#
        );
    }
}
