# Burn execution exec-47d7369f15d0

- ts: 2026-10-08T20:51:34Z
- lane: nvidia
- task_id: task-ace046a50969
- kind: testgen_rs (round 10)
- objective: generate 6 unit tests for canonical in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 5869f4c1f03cc19d
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14969
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-47d7369f15d0"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-47d7369f15d0.txt

## Output excerpt

#[cfg(test)]
mod tests_canonical {
    use super::*;
    use serde_json::json;

    #[test]
    fn empty_object_canonical() {
        let v = json!({});
        assert_eq!(canonical(&v).unwrap(), "{}");
    }

    #[test]
    fn nested_array_sorted_objects_canonical_any() {
        let v = json!({ "foo": [ {"z": 1, "a": 2} ] });
        let expected = r#"{"foo":[{"a":2,"z":1}]}"#;
        assert_eq!(canonical_any(&v).unwrap(), expected);
    }

    #[test]
    fn primitive_values_canonical_any() {
        let v = json!({ "bool": true, "null": null, "str": "hello\nworld" });
        let expected = r#"{"bool":true,"null":null,"str":"hello\nworld"}"#;
        assert_eq!(canonical_any(&v).unwrap(), expected);
    }

    #[test]
    fn canonical_rejects_non_object_top_level() {
        let v = json!([1, 2, 3]);
        assert!(canonical(&v).is_err());
    }

    #[test]
    fn canonical_any_rejects_floats() {
        let v = json!({ "x": 1.5 });
        assert!(canonical_any(&v).is_err());
    }

    #[test]
    fn adversarial_deep_nesting_does_not_panic() {
        let mut v = json!([]);
        for _ in 0..200 {
            v = json!([v]);
        }
        // Should succeed without overflow or panic
        let res = canonical_any(&v);
        assert!(res.is_ok());
        let s = res.unwrap();
        assert!(!s.is_empty());
    }
}
