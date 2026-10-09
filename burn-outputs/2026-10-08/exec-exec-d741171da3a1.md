# Burn execution exec-d741171da3a1

- ts: 2026-10-08T20:28:59Z
- lane: nvidia
- task_id: task-be8a8d9d6201
- kind: testgen_rs (round 3)
- objective: generate 6 unit tests for canonical in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 99e5afe5bd15c2df
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18344
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-d741171da3a1"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-d741171da3a1.txt

## Output excerpt

#[cfg(test)]
mod tests_canonical {
    use super::*;
    use serde_json::json;

    #[test]
    fn empty_object() {
        assert_eq!(canonical(&json!({})).unwrap(), "{}");
    }

    #[test]
    fn nested_keys_sorted() {
        let v = json!({"c": 3, "a": {"y": 2, "x": 1}});
        assert_eq!(canonical(&v).unwrap(), r#"{"a":{"x":1,"y":2},"c":3}"#);
    }

    #[test]
    fn arrays_keep_order() {
        let v = json!({"arr": [2, 1, 3], "b": 0});
        assert_eq!(canonical(&v).unwrap(), r#"{"arr":[2,1,3],"b":0}"#);
    }

    #[test]
    fn top_level_must_be_object() {
        assert!(canonical(&json!([1, 2, 3])).is_err());
    }

    #[test]
    fn floats_are_rejected() {
        assert!(canonical(&json!({"x": 1.5})).is_err());
    }

    #[test]
    fn adversarial_deep_nesting() {
        // Build a nesting depth of 100 objects: {"a":{"a":{...}}}
        let mut v = json!({});
        let mut cur = &mut v;
        for _ in 0..100 {
            if let serde_json::Value::Object(map) = cur {
                map.insert("a".to_string(), json!({}));
                if let serde_json::Value::Object(next) = map.get_mut("a").unwrap() {
                    cur = next;
                } else {
                    break;
                }
            } else {
                break;
            }
        }
        // Should not panic and produce a canonical string
        let _ = canonical(&v).expect("deep nesting should canonicalize without error");
    }
}
