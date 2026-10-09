# Burn execution exec-e95bfeb632dd

- ts: 2026-10-08T20:58:05Z
- lane: nvidia
- task_id: task-289364d880de
- kind: testgen_rs (round 12)
- objective: generate 6 unit tests for canonical_value in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 68a45c198b6d7b55
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 10856
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-e95bfeb632dd"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-e95bfeb632dd.txt

## Output excerpt

#[cfg(test)]
mod tests_canonical_value {
    use super::*;
    use serde_json::json;

    #[test]
    fn empty_object() {
        let v = json!({});
        assert_eq!(canonical_value(&v).unwrap(), json!({}));
    }

    #[test]
    fn nested_arrays_and_objects() {
        let v = json!({
            "c": [{"z": 9, "a": 1}, 2],
            "a": {"b": 2, "a": 1}
        });
        let expected = json!({
            "a": {"a": 1, "b": 2},
            "c": [{"a": 1, "z": 9}, 2]
        });
        assert_eq!(canonical_value(&v).unwrap(), expected);
    }

    #[test]
    fn integer_numbers_preserved() {
        let v = json!({ "x": 42, "y": -7, "z": 0 });
        assert_eq!(canonical_value(&v).unwrap(), v);
    }

    #[test]
    fn float_rejected() {
        assert!(canonical_value(&json!({"num": 3.14})).is_err());
        assert!(canonical_value(&json!({"num": -0.0})).is_err());
    }

    #[test]
    fn non_number_values_pass() {
        let v = json!({
            "str": "hello",
            "bool": true,
            "null": null,
            "arr": [1, "two", false]
        });
        let res = canonical_value(&v).unwrap();
        assert_eq!(res, v);
    }

    #[test]
    fn adversarial_deep_nesting() {
        let mut v = json!({});
        let mut cur = &mut v;
        for i in 0..200 {
            if let serde_json::Value::Object(map) = cur {
                map.insert(format!("key{}", i), json!({}));
                if let Some(val) = map.get_mut(&format!("key{}", i)) {
                    cur = val;
                } else { break; }
            } else { break; }
        }
        let _ = canonical_value(&v).expect("deep nesting should succeed");
    }
}
