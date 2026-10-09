# Burn execution exec-d67036afa9bd

- ts: 2026-10-08T20:56:10Z
- lane: nvidia
- task_id: task-e0026a0d6939
- kind: testgen_rs (round 11)
- objective: generate 6 unit tests for canonical in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 848c59e0e4db5303
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 13473
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-d67036afa9bd"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-d67036afa9bd.txt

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
    fn nested_array_preserves_order() {
        let v = json!({"a": [{"z":1,"a":2}, [3,2,1]]});
        let expected = r#"{"a":[{"a":2,"z":1],[3,2,1]]}"#;
        assert_eq!(canonical(&v).unwrap(), expected);
    }

    #[test]
    fn large_integer_preserved() {
        let v = json!({"big": 9007199254740991, "small": -9007199254740991});
        let expected = r#"{"big":9007199254740991,"small":-9007199254740991}"#;
        assert_eq!(canonical(&v).unwrap(), expected);
    }

    #[test]
    fn top_level_not_object_error() {
        let v = json!(["a","b"]);
        assert!(canonical(&v).is_err());
    }

    #[test]
    fn float_nested_error() {
        let v = json!({"outer": {"inner": 3.14}});
        assert!(canonical(&v).is_err());
    }

    #[test]
    fn adversarial_deep_nesting() {
        let mut v = json!({});
        let mut cur = &mut v;
        for _ in 0..1000 {
            if let Value::Object(map) = cur {
                map.insert("next".to_string(), json!({}));
                if let Some(val) = map.get_mut("next") {
                    cur = val;
                } else {
                    break;
                }
            } else {
                break;
            }
        }
        let res = canonical(&v);
        assert!(res.is_ok(), "Deep nesting should not cause panic");
        let s = res.unwrap();
        assert!(!s.is_empty());
    }
}
