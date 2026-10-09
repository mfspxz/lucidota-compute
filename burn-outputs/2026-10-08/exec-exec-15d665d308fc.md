# Burn execution exec-15d665d308fc

- ts: 2026-10-08T20:20:38Z
- lane: nvidia
- task_id: task-d7381cba7d42
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for canonical_value in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: e0ee118afa79fac9
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15530
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-15d665d308fc"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-15d665d308fc.txt

## Output excerpt

#[cfg(test)]
mod tests_canonical_value {
    use super::*;
    use serde_json::json;
    use serde_json::{Map, Number, Value};

    #[test]
    fn empty_object() {
        let v = json!({});
        assert_eq!(canonical_value(&v).unwrap(), json!({}));
    }

    #[test]
    fn nested_arrays_preserve_order() {
        let v = json!({"a": [1,2,{"c":3, "b":2}], "b": []});
        let expected = json!({"a": [1,2,{"b":2,"c":3}], "b": []});
        assert_eq!(canonical_value(&v).unwrap(), expected);
    }

    #[test]
    fn primitives_unchanged() {
        let v = json!({
            "null": null,
            "bool": true,
            "int": -42,
            "uint": 9999999999999999999u64,
            "str": "hello\n\t"
        });
        assert_eq!(canonical_value(&v).unwrap(), v);
    }

    #[test]
    fn rejects_floats() {
        assert!(canonical_value(&json!({"x": 0.0})).is_err());
        assert!(canonical_value(&json!({"x": 1.0})).is_err());
    }

    #[test]
    fn rejects_nan_and_inf() {
        let nan = Value::Number(Number::from_f64(0.0/0.0).unwrap());
        let inf = Value::Number(Number::from_f64(1.0/0.0).unwrap());
        assert!(canonical_value(&nan).is_err());
        assert!(canonical_value(&inf).is_err());
    }

    #[test]
    fn adversarial_deep_nesting_does_not_panic() {
        let mut v = Value::Object(Map::new());
        let mut cur = &mut v;
        for _ in 0..1000 {
            let mut map = Map::new();
            map.insert("next".to_string(), Value::Object(Map::new()));
            *cur = Value::Object(map);
            if let Value::Object(ref mut m) = cur {
                cur = m.get_mut("next").unwrap();
            }
        }
        let res = canonical_value(&v);
        assert!(res.is_ok());
    }
}
