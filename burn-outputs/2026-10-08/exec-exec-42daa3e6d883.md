# Burn execution exec-42daa3e6d883

- ts: 2026-10-08T20:30:29Z
- lane: nvidia
- task_id: task-0f038d7334f5
- kind: testgen_rs (round 3)
- objective: generate 6 unit tests for canonical in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: bc8505fb1e3b16d0
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 27433
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-42daa3e6d883"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-42daa3e6d883.txt

## Output excerpt

#[cfg(test)]
mod tests_canonical {
    use super::*;
    use serde_json::json;

    #[test]
    fn canonical_empty_object() {
        let v = json!({});
        assert_eq!(canonical(&v).unwrap(), r#"{}"#);
    }

    #[test]
    fn canonical_sorted_nested() {
        let v = json!({"c": 1, "a": {"x": 9, "m": 2}, "b": []});
        assert_eq!(
            canonical(&v).unwrap(),
            r#"{"a":{"m":2,"x":9},"b":[],"c":1}"#
        );
    }

    #[test]
    fn canonical_array_keeps_order() {
        let v = json!({"arr": [{"z":1},{"a":2}]});
        assert_eq!(
            canonical(&v).unwrap(),
            r#"{"arr":[{"a":2},{"z":1}]}"#
        );
    }

    #[test]
    fn canonical_top_level_array_err() {
        let v = json!([1,2,3]);
        assert!(canonical(&v).is_err());
    }

    #[test]
    fn canonical_float_err() {
        let v = json!({"pi": 3.14});
        assert!(canonical(&v).is_err());
    }

    #[test]
    fn adversarial_large_integer() {
        let big = 18446744073709551615u64;
        let v = json!({"max": big});
        assert!(canonical(&v).is_ok());
        let s = canonical(&v).unwrap();
        assert!(s.contains("18446744073709551615"));
    }
}
