# Burn execution exec-23a93703e08c

- ts: 2026-10-08T20:56:17Z
- lane: nvidia
- task_id: task-a07ed5201970
- kind: testgen_rs (round 11)
- objective: generate 6 unit tests for canonical_value in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 95d24cb1f3aac33f
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 20112
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-23a93703e08c"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-23a93703e08c.txt

## Output excerpt

#[cfg(test)]
mod tests_canonical_value {
    use super::*;
    use serde_json::{json, Map, Value};
    use std;

    #[test]
    fn empty_object() {
        let v = json!({});
        assert_eq!(canonical_value(&v).unwrap(), Value::Object(Map::new()));
    }

    #[test]
    fn nested_arrays_and_objects() {
        let v = json!({
            "arr": [{"b":2, "a":1}, [3,2,1]],
            "obj": {"z": 9, "a": {"y":8, "x":7}}
        });
        let expected = json!({
            "arr": [{"a":1,"b":2}, [1,2,3]],
            "obj": {"a":{"x":7,"y":8},"z":9}
        });
        assert_eq!(canonical_value(&v).unwrap(), expected);
    }

    #[test]
    fn boundary_integer_numbers() {
        let v = json!({
            "min_i64": std::i64::MIN,
            "max_u64": std::u64::MAX,
            "zero": 0
        });
        assert_eq!(canonical_value(&v).unwrap(), v);
    }

    #[test]
    fn error_on_float() {
        let v = json!({"pi": 3.14});
        assert!(canonical_value(&v).is_err());
    }

    #[test]
    fn error_on_mixed_float_in_array() {
        let v = json!({"nums": [1, 2.0, 3]});
        assert!(canonical_value(&v).is_err());
    }

    #[test]
    fn adversarial_deep_nesting_does_not_panic() {
        let mut v = json!(null);
        for _ in 0..1000 {
            v = json!({"level": v});
        }
        let res = canonical_value(&v);
        assert!(res.is_ok());
    }
}
