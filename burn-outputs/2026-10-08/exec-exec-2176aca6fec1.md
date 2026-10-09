# Burn execution exec-2176aca6fec1

- ts: 2026-10-08T20:38:46Z
- lane: nvidia
- task_id: task-7ed76ad3f4e5
- kind: testgen_rs (round 6)
- objective: generate 6 unit tests for hash_record in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 61172efce78cecc4
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 17893
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-2176aca6fec1"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-2176aca6fec1.txt

## Output excerpt

#[cfg(test)]
mod tests_hash_record {
    use super::*;
    use serde_json::{json, Map, Value};
    use std::collections::HashMap;

    #[test]
    fn hash_record_returns_hex_string() {
        let v = json!({"foo": "bar"});
        let hash = hash_record(&v).expect("hashing succeeded");
        assert_eq!(hash.len(), 64);
        assert!(hash.chars().all(|c| c.is_ascii_hexdigit()));
    }

    #[test]
    fn hash_record_key_order_insensitive() {
        let v1 = json!({"z": 1, "a": 2});
        let v2 = json!({"a": 2, "z": 1});
        assert_eq!(
            hash_record(&v1).expect("hash1"),
            hash_record(&v2).expect("hash2")
        );
    }

    #[test]
    fn hash_record_nested_stable() {
        let v = json!({
            "outer": {
                "inner": [1, 2, {"x": 9, "y": 0}]
            },
            "seq": [{"a": 1}, {"b": 2}]
        });
        let h1 = hash_record(&v).expect("hash");
        let h2 = hash_record(&v).expect("hash again");
        assert_eq!(h1, h2);
    }

    #[test]
    fn hash_record_err_on_float() {
        let v = json!({"pi": 3.14});
        assert!(hash_record(&v).is_err());
    }

    #[test]
    fn hash_record_err_on_float_in_array() {
        let v = json!({"nums": [1, 2.0, 3]});
        assert!(hash_record(&v).is_err());
    }

    #[test]
    fn hash_record_adversarial_large_input_does_not_panic() {
        let mut map = Map::new();
        for i in 0..10_000 {
            map.insert(format!("k{}", i), json!(0));
        }
        let big_v = Value::Object(map);
        assert!(hash_record(&big_v).is_ok());
    }
}
