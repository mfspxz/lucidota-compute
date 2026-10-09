# Burn execution exec-aa54e9b1ac0f

- ts: 2026-10-08T20:59:23Z
- lane: nvidia
- task_id: task-60ae44367347
- kind: testgen_rs (round 12)
- objective: generate 6 unit tests for canonical in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: e7e88bf6947a8953
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 10812
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-aa54e9b1ac0f"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-aa54e9b1ac0f.txt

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
    fn nested_arrays_and_objects() {
        let v = json!({"c":[{"b":2,"a":1},3],"a":null});
        assert_eq!(canonical(&v).unwrap(), r#"{"a":null,"c":[{"a":1,"b":2},3]}"#);
    }

    #[test]
    fn integer_numbers_preserved() {
        let v = json!({"x":42,"y":-7});
        assert_eq!(canonical(&v).unwrap(), r#"{"x":42,"y":-7}"#);
    }

    #[test]
    fn top_level_non_object_error() {
        let v = json!(5);
        assert!(canonical(&v).is_err());
        let v = json!("hello");
        assert!(canonical(&v).is_err());
    }

    #[test]
    fn nested_float_rejected() {
        let v = json!({"arr":[1,2.5,3]});
        assert!(canonical(&v).is_err());
    }

    #[test]
    fn adversarial_deep_nesting() {
        let mut v = serde_json::Value::Object(serde_json::Map::new());
        let mut cur = &mut v;
        for _ in 0..1000 {
            let mut map = serde_json::Map::new();
            map.insert("next".to_string(), serde_json::Value::Object(serde_json::Map::new()));
            *cur = serde_json::Value::Object(map);
            if let serde_json::Value::Object(ref mut m) = cur {
                cur = m.get_mut("next").unwrap();
            }
        }
        assert!(canonical(&v).is_ok());
    }
}
