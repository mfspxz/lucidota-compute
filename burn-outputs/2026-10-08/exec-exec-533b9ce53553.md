# Burn execution exec-533b9ce53553

- ts: 2026-10-08T20:56:52Z
- lane: nvidia
- task_id: task-79c3054d93a2
- kind: testgen_rs (round 11)
- objective: generate 6 unit tests for keys_sorted_no_whitespace in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 5d00b39148fb7d72
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 49792
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-533b9ce53553"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-533b9ce53553.txt

## Output excerpt

#[cfg(test)]
mod tests_keys_sorted_no_whitespace {
    use super::*;
    use serde_json::json;

    #[test]
    fn empty_object() {
        let v = json!({});
        assert_eq!(canonical(&v).unwrap(), r#"{}"#);
    }

    #[test]
    fn single_key_sorted() {
        let v = json!({"a": 1});
        assert_eq!(canonical(&v).unwrap(), r#"{"a":1}"#);
    }

    #[test]
    fn nested_already_sorted() {
        let v = json!({"c": {"b": {"a": 1}}});
        assert_eq!(canonical(&v).unwrap(), r#"{"c":{"b":{"a":1}}}"#);
    }

    #[test]
    fn top_level_array_is_err() {
        let v = json!([1, 2, 3]);
        assert!(canonical(&v).is_err());
    }

    #[test]
    fn nan_is_err() {
        let v = json!({"x": f64::NAN});
        assert!(canonical(&v).is_err());
    }

    #[test]
    fn adversarial_deep_nesting_does_not_panic() {
        fn nest(n: usize) -> serde_json::Value {
            if n == 0 {
                json!({})
            } else {
                json!({"a": nest(n - 1)})
            }
        }
        let v = nest(200);
        let _ = canonical(&v).expect("deep nesting should not panic");
    }
}
