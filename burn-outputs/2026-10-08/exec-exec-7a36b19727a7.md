# Burn execution exec-7a36b19727a7

- ts: 2026-10-08T20:49:51Z
- lane: nvidia
- task_id: task-4daafad8a206
- kind: testgen_rs (round 9)
- objective: generate 6 unit tests for keys_sorted_no_whitespace in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 8dc5eb88824a33d4
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 22177
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-7a36b19727a7"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-7a36b19727a7.txt

## Output excerpt

#[cfg(test)]
mod tests_keys_sorted_no_whitespace {
    use super::*;
    use serde_json::json;

    #[test]
    fn empty_object() {
        let v = json!({});
        assert_eq!(keys_sorted_no_whitespace(&v).unwrap(), r#"{}"#);
    }

    #[test]
    fn single_key() {
        let v = json!({"x": 42});
        assert_eq!(keys_sorted_no_whitespace(&v).unwrap(), r#"{"x":42}"#);
    }

    #[test]
    fn nested_object_sorting() {
        let v = json!({"z":1,"a":{"y":2,"b":3}});
        assert_eq!(keys_sorted_no_whitespace(&v).unwrap(), r#"{"a":{"b":3,"y":2},"z":1}"#);
    }

    #[test]
    fn array_preserves_order() {
        let v = json!({"a":[2,1,3]});
        assert_eq!(keys_sorted_no_whitespace(&v).unwrap(), r#"{"a":[2,1,3]}"#);
    }

    #[test]
    fn error_on_float() {
        let v = json!({"x":1.5});
        assert!(keys_sorted_no_whitespace(&v).is_err());
    }

    #[test]
    fn adversarial_deep_nesting() {
        let mut v = json!({});
        let mut cur = &mut v;
        for i in 0..1000 {
            *cur = json!({format!("k{i}": cur});
        }
        let res = keys_sorted_no_whitespace(&v);
        assert!(res.is_ok());
        let s = res.unwrap();
        assert!(s.contains('"'));
    }
}
