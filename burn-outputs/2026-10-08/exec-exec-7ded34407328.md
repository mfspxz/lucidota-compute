# Burn execution exec-7ded34407328

- ts: 2026-10-08T20:41:55Z
- lane: nvidia
- task_id: task-8d52f382cb58
- kind: testgen_rs (round 7)
- objective: generate 6 unit tests for canonical in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 7692dbf00d1574a7
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 17371
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-7ded34407328"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-7ded34407328.txt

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
    fn nested_arrays_and_objects_sorted() {
        let v = json!({
            "c": [{"z": 1, "a": 2}],
            "a": {"x": 9, "b": [5, {"y": 0}]}
        });
        let expected = r#"{"a":{"b":[5,{"y":0}],"x":9},"c":[{"a":2,"z":1}]}"#;
        assert_eq!(canonical(&v).unwrap(), expected);
    }

    #[test]
    fn integer_numbers_preserved() {
        let v = json!({ "big": 123456789012345, "neg": -98765 });
        assert_eq!(canonical(&v).unwrap(), r#"{"big":123456789012345,"neg":-98765}"#);
    }

    #[test]
    fn top_level_must_be_object() {
        let v = json!([1,2,3]);
        assert!(canonical(&v).is_err());
        let v = json!("string");
        assert!(canonical(&v).is_err());
    }

    #[test]
    fn floats_rejected_even_in_nested() {
        let v = json!({"a": 1.0});
        assert!(canonical(&v).is_err());
        let v = json!({"b": {"c": 2.5}});
        assert!(canonical(&v).is_err());
    }

    #[test]
    fn adversarial_deep_nesting_does_not_panic() {
        let mut v = json!({});
        let mut cur = &mut v;
        for i in 0..1000 {
            if let serde_json::Value::Object(map) = cur {
                map.insert(format!("key{i}"), serde_json::Value::Object(serde_json::Map::new()));
                if let Some(serde_json::Value::Object(next)) = map.get_mut(&format!("key{i}")) {
                    cur = next;
                } else {
                    break;
                }
            } else {
                break;
            }
        }
        let res = canonical(&v);
        assert!(res.is_ok(), "canonical should not panic on deep nesting");
        let s = res.unwrap();
        assert!(s.starts_with('{') && s.ends_with('}'));
    }
}
