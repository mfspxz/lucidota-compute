# Burn execution exec-44ef6c9965e4

- ts: 2026-10-08T20:43:22Z
- lane: nvidia
- task_id: task-19cd30166454
- kind: testgen_rs (round 7)
- objective: generate 6 unit tests for keys_sorted_no_whitespace in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 1d10c03a0679fd72
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19728
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-44ef6c9965e4"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-44ef6c9965e4.txt

## Output excerpt

#[cfg(test)]
mod tests_keys_sorted_no_whitespace {
    use super::*;

    #[test]
    fn top_level_key_order() {
        let v = json!({"z": 1, "a": 2});
        assert_eq!(canonical(&v).unwrap(), r#"{"a":2,"z":1}"#);
    }

    #[test]
    fn nested_object_key_order() {
        let v = json!({"c": {"y": 9, "x": 8}, "a": 1});
        assert_eq!(canonical(&v).unwrap(), r#"{"a":1,"c":{"x":8,"y":9}}"#);
    }

    #[test]
    fn empty_and_singleton() {
        let empty = json!({});
        assert_eq!(canonical(&empty).unwrap(), r#"{}"#);
        let single = json!({"only": null});
        assert_eq!(canonical(&single).unwrap(), r#"{"only":null}"#);
    }

    #[test]
    fn rejects_non_integer_numbers() {
        assert!(canonical(&json!({"x": 1.5})).is_err());
        assert!(canonical(&json!({"x": -0.0})).is_err());
    }

    #[test]
    fn rejects_non_object_values() {
        assert!(canonical(&json!(true)).is_err());
        assert!(canonical(&json!(null)).is_err());
    }

    #[test]
    fn adversarial_deep_nesting() {
        let mut v = json!({});
        let mut cur = &mut v;
        for _ in 0..1000 {
            *cur = json!({"next": {}});
            if let Some(obj) = cur.as_object_mut() {
                cur = obj.get_mut("next").unwrap();
            }
        }
        let result = canonical(&v);
        assert!(result.is_ok(), "deep nesting caused error: {:?}", result);
        let out = result.unwrap();
        assert!(!out.contains(' '), "output contains whitespace: {}", out);
        assert!(!out.contains('\n'), "output contains newline");
        assert!(!out.contains('\r'), "output contains carriage return");
        assert!(!out.contains('\t'), "output contains tab");
    }
}
