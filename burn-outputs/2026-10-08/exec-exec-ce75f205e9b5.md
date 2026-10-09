# Burn execution exec-ce75f205e9b5

- ts: 2026-10-08T20:49:34Z
- lane: nvidia
- task_id: task-d12d0e420cd9
- kind: testgen_rs (round 9)
- objective: generate 6 unit tests for canonical_value in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: db597e37e6212c16
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 7801
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-ce75f205e9b5"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-ce75f205e9b5.txt

## Output excerpt

#[cfg(test)]
mod tests_canonical_value {
    use super::canonical_value;
    use serde_json::{json, Value};

    #[test]
    fn happy_path_empty_object() {
        let v = json!({});
        assert_eq!(canonical_value(&v).unwrap(), Value::Object(default::default()));
    }

    #[test]
    fn happy_path_nested_arrays_and_objects() {
        let v = json!({
            "arr": [{"z": 1, "a": 2}, [3, {"b": 4}]],
            "obj": {"c": 5, "b": 6}
        });
        let expected = json!({
            "arr": [{"a": 2, "z": 1}, [3, {"b": 4}]],
            "obj": {"b": 6, "c": 5}
        });
        assert_eq!(canonical_value(&v).unwrap(), expected);
    }

    #[test]
    fn happy_path_primitives() {
        let v = json!({
            "bool": true,
            "null": null,
            "int": -42,
            "uint": 999_999_999_999_999
        });
        assert_eq!(canonical_value(&v).unwrap(), v);
    }

    #[test]
    fn error_path_float_rejected() {
        let v = json!({"x": 3.14});
        assert!(canonical_value(&v).is_err());
    }

    #[test]
    fn error_path_nan_inf_rejected() {
        // serde_json represents NaN/Infinity as f64, which is rejected
        let v_nan = json!({"nan": f64::NAN});
        let v_inf = json!({"inf": f64::INFINITY});
        assert!(canonical_value(&v_nan).is_err());
        assert!(canonical_value(&v_inf).is_err());
    }

    #[test]
    #[should_panic]
    fn adversarial_deep_recursion() {
        // Build a deeply nested object (depth 10_000) to test recursion limits.
        // This should cause a stack overflow and panic, which we allow.
        fn nest(depth: usize) -> Value {
            if depth == 0 {
                json!({"leaf": 0})
            } else {
                json!({"nest": nest(depth - 1)})
            }
        }
        let v = nest(10_000);
        let _ = canonical_value(&v).unwrap(); // should not reach here
    }
}
