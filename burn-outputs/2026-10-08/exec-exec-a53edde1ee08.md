# Burn execution exec-a53edde1ee08

- ts: 2026-10-08T20:48:39Z
- lane: nvidia
- task_id: task-2263de13c658
- kind: testgen_rs (round 9)
- objective: generate 6 unit tests for keys_sorted_no_whitespace in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: cdf80f468a118728
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 28287
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-a53edde1ee08"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-a53edde1ee08.txt

## Output excerpt

#[cfg(test)]
mod tests_keys_sorted_no_whitespace {
    use super::keys_sorted_no_whitespace;
    use serde_json::json;

    #[test]
    fn test_empty_object() {
        let v = json!({});
        keys_sorted_no_whitespace(&v);
    }

    #[test]
    fn test_single_key() {
        let v = json!({"a": 1});
        keys_sorted_no_whitespace(&v);
    }

    #[test]
    fn test_nested_mixed_order() {
        let v = json!({"z": 1, "a": {"y": 2, "b": 3}});
        keys_sorted_no_whitespace(&v);
    }

    #[test]
    #[should_panic]
    fn test_float_rejected() {
        let v = json!({"x": 1.5});
        keys_sorted_no_whitespace(&v);
    }

    #[test]
    #[should_panic]
    fn test_array_rejected() {
        let v = json!({"arr": [1, 2, 3]});
        keys_sorted_no_whitespace(&v);
    }

    #[test]
    fn test_adversarial_deep_nesting() {
        let mut v = json!({});
        let mut cur = &mut v;
        for _ in 0..1000 {
            *cur = json!({"inner": json!({})});
            if let Some(map) = cur.as_object_mut() {
                cur = map.get_mut("inner").unwrap();
            }
        }
        keys_sorted_no_whitespace(&v);
    }
}
