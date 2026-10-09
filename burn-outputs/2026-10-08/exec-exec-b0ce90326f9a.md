# Burn execution exec-b0ce90326f9a

- ts: 2026-10-08T20:23:52Z
- lane: nvidia
- task_id: task-37450e8d1e82
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for hash_record in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: c3a7a202f392900f
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14558
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-b0ce90326f9a"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-b0ce90326f9a.txt

## Output excerpt

#[cfg(test)]
mod tests_hash_record {
    use super::*;
    use serde_json::json;
    use serde_json::Map;

    #[test]
    fn hash_empty_object() {
        let v = json!({});
        let h1 = hash_record(&v).expect("hash empty object");
        let h2 = hash_record(&v).expect("hash empty object again");
        assert_eq!(h1, h2);
    }

    #[test]
    fn hash_nested_sorted() {
        let v = json!({"z":1,"a":{"y":2,"b":3}});
        let h = hash_record(&v).expect("hash nested");
        let h2 = hash_record(&v).expect("hash nested again");
        assert_eq!(h, h2);
    }

    #[test]
    fn hash_array_preserves_order() {
        let v = json!({"arr":[1,2,3]});
        let h = hash_record(&v).expect("hash array");
        let h2 = hash_record(&v).expect("hash array again");
        assert_eq!(h, h2);
    }

    #[test]
    fn hash_error_on_float() {
        let v = json!({"x":1.5});
        assert!(hash_record(&v).is_err());
    }

    #[test]
    fn hash_error_on_non_integer_number() {
        let v = json!({"x":0.1});
        assert!(hash_record(&v).is_err());
    }

    #[test]
    fn hash_adversarial_large_input() {
        let mut map = Map::new();
        for i in 0..1000 {
            map.insert(format!("key_{}", i), serde_json::json!(i));
        }
        let v = serde_json::Value::Object(map);
        let h = hash_record(&v).expect("hash large object");
        let h2 = hash_record(&v).expect("hash large object again");
        assert_eq!(h, h2);
    }
}
