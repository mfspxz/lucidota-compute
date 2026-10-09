# Burn execution exec-faaa906606a3

- ts: 2026-10-08T20:19:20Z
- lane: nvidia
- task_id: task-99b5906845f9
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for canonical_any in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 512cab3986315d86
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 17020
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-faaa906606a3"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-faaa906606a3.txt

## Output excerpt

#[cfg(test)]
mod tests_canonical_any {
    use super::*;
    use serde_json::json;

    #[test]
    fn empty_object() {
        let v = json!({});
        assert_eq!(canonical_any(&v).unwrap(), "{}");
    }

    #[test]
    fn sorted_keys_and_nested() {
        let v = json!({"z": 1, "a": {"y": 2, "b": 3}, "m": [{"c": 5, "a": 4}]});
        let expected = r#"{"a":{"b":3,"y":2},"m":[{"a":4,"c":5}],"z":1}"#;
        assert_eq!(canonical_any(&v).unwrap(), expected);
    }

    #[test]
    fn boundary_integers() {
        let max_i64 = i64::MAX;
        let min_i64 = i64::MIN;
        let v = json!({"max": max_i64, "min": min_i64});
        let expected = format!(r#"{{"max":{},"min":{}}}"#, max_i64, min_i64);
        assert_eq!(canonical_any(&v).unwrap(), expected);
    }

    #[test]
    fn rejects_floats() {
        assert!(canonical_any(&json!({"x": 1.0})).is_err());
        assert!(canonical_any(&json!({"arr": [1, 2.5, 3]})).is_err());
    }

    #[test]
    fn adversarial_large_input() {
        let big_str = "x".repeat(1_000_000);
        let v = json!({"data": big_str});
        let res = canonical_any(&v).expect("canonical_any should succeed");
        assert!(res.starts_with('\"') && res.ends_with('\"'));
        assert_eq!(res.len(), big_str.len() + 2);
    }
}
