# Burn execution exec-dc9d18735958

- ts: 2026-10-08T20:24:02Z
- lane: nvidia
- task_id: task-ae0dd6c10b73
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for keys_sorted_no_whitespace in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 6fdb4afaeed3c662
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 23340
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-dc9d18735958"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-dc9d18735958.txt

## Output excerpt

#[cfg(test)]
mod tests_keys_sorted_no_whitespace {
    use super::*;
    use serde_json::{json, Map, Value};

    #[test]
    fn empty_object() {
        let v = json!({});
        assert_eq!(canonical(&v).unwrap(), r#"{}"#);
    }

    #[test]
    fn single_key() {
        let v = json!({"a": 42});
        assert_eq!(canonical(&v).unwrap(), r#"{"a":42}"#);
    }

    #[test]
    fn deep_nested_sorting() {
        let v = json!({
            "z": 1,
            "a": {
                "y": 2,
                "b": {
                    "c": 3,
                    "a": 0
                }
            }
        });
        assert_eq!(
            canonical(&v).unwrap(),
            r#"{"a":{"b":{"a":0,"c":3},"y":2},"z":1}"#
        );
    }

    #[test]
    fn rejects_float() {
        let v = json!({"x": 1.5});
        assert!(canonical(&v).is_err());
    }

    #[test]
    fn rejects_negative_float() {
        let v = json!({"x": -2.3});
        assert!(canonical(&v).is_err());
    }

    #[test]
    fn adversarial_deep_nesting_no_panic() {
        let mut v = json!({});
        let mut cur: &mut Value = &mut v;
        for i in 0..1000 {
            if let Value::Object(map) = cur {
                map.insert(
                    format!("k{}", i),
                    Value::Object(Map::new()),
                );
                if let Some(val) = map.get_mut(&format!("k{}", i)) {
                    cur = val;
                } else {
                    break;
                }
            } else {
                break;
            }
        }
        let result = std::panic::catch_unwind(|| canonical(&v));
        assert!(result.is_ok());
    }
}
