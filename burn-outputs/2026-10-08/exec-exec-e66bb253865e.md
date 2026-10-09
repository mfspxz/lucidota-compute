# Burn execution exec-e66bb253865e

- ts: 2026-10-08T20:19:22Z
- lane: nvidia
- task_id: task-d949ec982602
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for keys_sorted_no_whitespace in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 34a544c4ffa0426d
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14180
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-e66bb253865e"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-e66bb253865e.txt

## Output excerpt

#[cfg(test)]
mod tests_keys_sorted_no_whitespace {
    use super::*;
    use serde_json::{json, Map};

    #[test]
    fn empty_object() {
        let v = json!({});
        assert_eq!(canonical(&v).unwrap(), r#"{}"#);
    }

    #[test]
    fn single_key() {
        let v = json!({"x":42});
        assert_eq!(canonical(&v).unwrap(), r#"{"x":42}"#);
    }

    #[test]
    fn nested_sorted() {
        let v = json!({"c":{}, "a":{"z":1,"b":2}});
        assert_eq!(canonical(&v).unwrap(), r#"{"a":{"b":2,"z":1},"c":{}}"#);
    }

    #[test]
    fn rejects_floats() {
        assert!(canonical(&json!({"x":1.5})).is_err());
    }

    #[test]
    fn rejects_non_object_top_level() {
        assert!(canonical(&json!([1,2,3])).is_err());
        assert!(canonical(&json!(true)).is_err());
        assert!(canonical(&json!(null)).is_err());
    }

    #[test]
    fn adversarial_unicode_and_many_keys() {
        let mut map = Map::new();
        for i in 0..1000 {
            let key = format!("key_{}_{}", i, "🚀");
            map.insert(key, json!(i));
        }
        let v = json!(map);
        let result = canonical(&v).expect("canonical should succeed");
        assert!(result.starts_with(r#"{"key_0_🚀":0,"#));
    }
}
