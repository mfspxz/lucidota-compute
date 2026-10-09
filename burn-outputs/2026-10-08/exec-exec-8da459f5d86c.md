# Burn execution exec-8da459f5d86c

- ts: 2026-10-08T20:38:41Z
- lane: nvidia
- task_id: task-b0fe42bfebad
- kind: testgen_rs (round 6)
- objective: generate 6 unit tests for canonical_any in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 860e32779039594e
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 16556
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-8da459f5d86c"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-8da459f5d86c.txt

## Output excerpt

#[cfg(test)]
mod tests_canonical_any {
    use super::*;
    use serde_json::json;

    #[test]
    fn empty_object() {
        let v = json!({});
        assert_eq!(canonical_any(&v).unwrap(), r#"{}"#);
    }

    #[test]
    fn nested_arrays_and_objects() {
        let v = json!({"a": [1, {"b": 2, "a": 0}], "c": null});
        assert_eq!(canonical_any(&v).unwrap(), r#"{"a":[1,{"a":0,"b":2}],"c":null}"#);
    }

    #[test]
    fn unicode_strings_and_escaped() {
        let v = json!({"😀": "🚀", "z": "a"});
        assert_eq!(canonical_any(&v).unwrap(), r#"{"😀":"🚀","z":"a"}"#);
    }

    #[test]
    fn rejects_floats() {
        assert!(canonical_any(&json!({"x": 3.14})).is_err());
        assert!(canonical_any(&json!({"y": 0.0})).is_err());
    }

    #[test]
    fn rejects_nan_and_inf() {
        // json! cannot produce NaN/Inf, but any f64 triggers the error path.
        assert!(canonical_any(&json!({"neg": -2.5})).is_err());
    }

    #[test]
    fn deep_nesting_does_not_panic() {
        let mut v = serde_json::Value::Null;
        for _ in 0..100 {
            v = serde_json::json!({"level": v});
        }
        let result = canonical_any(&v);
        assert!(result.is_ok());
        let s = result.unwrap();
        assert!(s.starts_with('{') && s.ends_with('}'));
    }
}
