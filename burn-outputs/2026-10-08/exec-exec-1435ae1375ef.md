# Burn execution exec-1435ae1375ef

- ts: 2026-10-08T20:40:03Z
- lane: nvidia
- task_id: task-b0822c89772b
- kind: testgen_rs (round 6)
- objective: generate 6 unit tests for keys_sorted_no_whitespace in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 49a844dab6b476f6
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15892
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-1435ae1375ef"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-1435ae1375ef.txt

## Output excerpt

#[cfg(test)]
mod tests_keys_sorted_no_whitespace {
    use super::*;
    use serde_json::json;
    use std::collections::BTreeMap;

    #[test]
    fn empty_object() {
        let v = json!({});
        assert_eq!(canonical(&v).unwrap(), r#"{}"#);
    }

    #[test]
    fn single_key() {
        let v = json!({"answer": 42});
        assert_eq!(canonical(&v).unwrap(), r#"{"answer":42}"#);
    }

    #[test]
    fn mixed_nesting_and_arrays() {
        let v = json!({
            "z": [9, 8],
            "a": {
                "b": 2,
                "y": {
                    "x": 1
                }
            }
        });
        assert_eq!(
            canonical(&v).unwrap(),
            r#"{"a":{"b":2,"y":{"x":1}},"z":[9,8]}"#
        );
    }

    #[test]
    fn rejects_floats() {
        let v = json!({"pi": 3.14});
        assert!(canonical(&v).is_err());
    }

    #[test]
    fn rejects_non_object_root() {
        let v = json!(42);
        assert!(canonical(&v).is_err());
    }

    #[test]
    fn adversarial_deep_recursion() {
        let mut v = json!({});
        let mut cur = &mut v;
        for i in 0..500 {
            if let serde_json::Value::Object(map) = cur {
                let key = format!("k{i}");
                map.insert(key, serde_json::Value::Object(BTreeMap::new()));
                if let Some(val) = map.get_mut(&key) {
                    if let serde_json::Value::Object(next) = val {
                        cur = next;
                    } else {
                        break;
                    }
                } else {
                    break;
                }
            } else {
                break;
            }
        }
        assert!(canonical(&v).is_ok(), "deep nesting should not panic");
    }
}
