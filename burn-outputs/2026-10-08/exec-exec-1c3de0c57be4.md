# Burn execution exec-1c3de0c57be4

- ts: 2026-10-08T21:11:20Z
- lane: nvidia
- task_id: task-c84a13db6e57
- kind: testgen_rs (round 16)
- objective: generate 6 unit tests for canonical_value in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: a5e8fdc7350007ad
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18889
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-1c3de0c57be4"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-1c3de0c57be4.txt

## Output excerpt

#[cfg(test)]
mod tests_canonical_value {
    use super::*;
    use serde_json::{json, Map, Value};

    #[test]
    fn empty_object() {
        let v = json!({});
        assert_eq!(canonical_value(&v).unwrap(), json!({}));
    }

    #[test]
    fn nested_array_and_object() {
        let v = json!({"arr": [{"c": 2, "a": 1}, [3, 2, 1]], "b": 0});
        let expected = json!({"arr": [{"a": 1, "c": 2}, [1, 2, 3]], "b": 0});
        assert_eq!(canonical_value(&v).unwrap(), expected);
    }

    #[test]
    fn preserves_strings_booleans_null() {
        let v = json!({"s": "hello", "b": true, "n": null});
        assert_eq!(canonical_value(&v).unwrap(), v);
    }

    #[test]
    fn rejects_float() {
        let v = json!({"x": 1.5});
        assert!(canonical_value(&v).is_err());
    }

    #[test]
    fn rejects_non_integral_number() {
        // A number that cannot be represented as an integer (e.g., large float) triggers the error.
        let big = serde_json::Number::from_f64(1e100).unwrap();
        let v = json!({"x": big});
        assert!(canonical_value(&v).is_err());
    }

    #[test]
    fn adversarial_deep_nesting() {
        // Build a deeply nested object (depth 1000) to stress recursion.
        let mut v = Value::Object(Map::new());
        for _ in 0..1000 {
            v = Value::Object(std::iter::once(("key".to_string(), v)).collect());
        }
        let res = canonical_value(&v);
        assert!(res.is_ok());
        let res_v = res.unwrap();
        assert!(matches!(res_v, Value::Object(_)));
    }
}
