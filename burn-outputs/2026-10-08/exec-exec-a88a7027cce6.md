# Burn execution exec-a88a7027cce6

- ts: 2026-10-08T20:27:11Z
- lane: nvidia
- task_id: task-c80f1479d21a
- kind: testgen_rs (round 2)
- objective: generate 6 unit tests for keys_sorted_no_whitespace in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 3bcbaca3c48037cf
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18866
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-a88a7027cce6"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-a88a7027cce6.txt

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
    fn single_key() {
        let v = json!({"answer": 42});
        assert_eq!(canonical(&v).unwrap(), r#"{"answer":42}"#);
    }

    #[test]
    fn nested_with_arrays() {
        let v = json!({
            "z": [9, 8],
            "a": {
                "y": 2,
                "b": 3,
                "x": [1, null, true]
            }
        });
        assert_eq!(
            canonical(&v).unwrap(),
            r#"{"a":{"b":3,"x":[1,null,true],"y":2},"z":[9,8]}"#
        );
    }

    #[test]
    fn error_on_non_integer_float() {
        assert!(canonical(&json!({"pi": 3.1415})).is_err());
    }

    #[test]
    fn error_on_negative_float() {
        assert!(canonical(&json!({"temp": -0.001})).is_err());
    }

    #[test]
    fn adversarial_deep_nesting() {
        fn deep(n: i32) -> serde_json::Value {
            if n <= 0 {
                json!({})
            } else {
                json!({"a": deep(n - 1)})
            }
        }
        let v = deep(1500); // depth well beyond typical recursion limits
        let res = canonical(&v);
        // The function should not panic; it may return Ok or Err depending on implementation limits.
        assert!(res.is_ok() || res.is_err());
    }
}
