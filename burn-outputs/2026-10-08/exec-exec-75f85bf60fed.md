# Burn execution exec-75f85bf60fed

- ts: 2026-10-08T20:19:22Z
- lane: nvidia
- task_id: task-80e558de9701
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for hash_record in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 8e4137b2b20139f2
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 16093
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-75f85bf60fed"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-75f85bf60fed.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_hash_record {
    use super::*;
    use serde_json::{json, Map, Value};

    #[test]
    fn hash_empty_object() {
        let v = json!({});
        let h = hash_record(&v).expect("hashing empty object should succeed");
        assert_eq!(h.len(), 64);
        assert!(h.chars().all(|c| c.is_ascii_hexdigit()));
    }

    #[test]
    fn hash_nested_deterministic() {
        let v1 = json!({"a": {"x": 1, "y": 2}, "b": 3});
        let v2 = json!({"b": 3, "a": {"y": 2, "x": 1}});
        assert_eq!(hash_record(&v1).unwrap(), hash_record(&v2).unwrap());
    }

    #[test]
    fn hash_large_object_boundary() {
        let mut map = Map::new();
        for i in 0..1000 {
            map.insert(format!("key_{:04}", i), Value::Number(i.into()));
        }
        let v = Value::Object(map);
        let h = hash_record(&v).expect("hashing large object should succeed");
        assert_eq!(h.len(), 64);
    }

    #[test]
    fn hash_rejects_floats() {
        assert!(hash_record(&json!({"x": 1.5})).is_err());
        assert!(hash_record(&json!({"y": -0.0})).is_err());
    }

    #[test]
    fn hash_rejects_arrays() {
        assert!(hash_record(&json!([1, 2, 3])).is_err());
        assert!(hash_record(&json!([])).is_err());
    }

    #[test]
    fn hash_adversarial_deep_nesting() {
        let mut v = Value::Object(Map::new());
        for _ in 0..10_000 {
            let mut m = Map::new();
            m.insert("next".to_string(), v.clone());
            v = Value::Object(m);
        }
        let res = hash_record(&v);
        assert!(res.is_ok() || res.is_err()); // ensure no panic
    }
}
```
