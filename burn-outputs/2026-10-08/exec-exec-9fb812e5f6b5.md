# Burn execution exec-9fb812e5f6b5

- ts: 2026-10-08T20:43:13Z
- lane: nvidia
- task_id: task-10f4dbd0e58e
- kind: testgen_rs (round 7)
- objective: generate 6 unit tests for canonical_value in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: b1603ce481fc7256
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14107
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-9fb812e5f6b5"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-9fb812e5f6b5.txt

## Output excerpt

#[cfg(test)]
mod tests_canonical_value {
    use super::*;
    use serde_json::json;

    #[test]
    fn empty_object() {
        let v = json!({});
        assert_eq!(canonical_value(&v).unwrap(), v);
    }

    #[test]
    fn sorted_keys_nested() {
        let v = json!({"z":1,"a":{"y":2,"b":3},"m":[5,4]});
        let expected = json!({"a":{"b":2,"y":3},"m":[5,4],"z":1});
        assert_eq!(canonical_value(&v).unwrap(), expected);
    }

    #[test]
    fn integer_numbers_preserved() {
        let v = json!({"x":42,"y":-7});
        assert_eq!(canonical_value(&v).unwrap(), v);
    }

    #[test]
    fn floats_rejected() {
        assert!(canonical_value(&json!({"x":1.5})).is_err());
        assert!(canonical_value(&json!({"x":3.0})).is_err());
    }

    #[test]
    fn adversarial_long_key() {
        let long_key = "a".repeat(10_000);
        let v = json!({long_key: 1});
        let res = canonical_value(&v);
        assert!(res.is_ok());
        let val = res.unwrap();
        if let serde_json::Value::Object(m) = val {
            assert_eq!(m.len(), 1);
            let (k, _) = m.iter().next().unwrap();
            assert_eq!(k, long_key);
        } else {
            panic!("expected object");
        }
    }
}
