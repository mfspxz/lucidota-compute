# Burn execution exec-6aff04f664b7

- ts: 2026-10-08T20:40:01Z
- lane: nvidia
- task_id: task-a2078cd72c4b
- kind: testgen_rs (round 6)
- objective: generate 6 unit tests for hash_record in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 12d1e27557b14683
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15206
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-6aff04f664b7"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-6aff04f664b7.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_hash_record {
    use super::*;
    use serde_json::json;

    #[test]
    fn hash_simple_object() {
        let v = json!({ "c": 3, "a": 1, "b": 2 });
        let h1 = hash_record(&v).expect("hash succeeded");
        let h2 = hash_record(&v).expect("hash succeeded");
        assert_eq!(h1, h2);
    }

    #[test]
    fn hash_empty_object() {
        let v = json!({});
        let h = hash_record(&v).expect("hash succeeded");
        assert_eq!(h.len(), 64);
        assert!(h.chars().all(|c| c.is_ascii_hexdigit()));
    }

    #[test]
    fn hash_array_stable() {
        let v = json!([1, "two", { "x": 10 }]);
        let h1 = hash_record(&v).expect("hash succeeded");
        let h2 = hash_record(&v).expect("hash succeeded");
        assert_eq!(h1, h2);
    }

    #[test]
    fn error_on_float() {
        let v = json!({ "pi": 3.14 });
        assert!(hash_record(&v).is_err());
    }

    #[test]
    fn error_on_nested_float() {
        let v = json!({ "inner": { "bad": 2.5 } });
        assert!(hash_record(&v).is_err());
    }

    #[test]
    fn adversarial_deep_nesting() {
        let mut v = json!({});
        for _ in 0..100 {
            v = json!({ "a": v });
        }
        let h = hash_record(&v).expect("hash succeeded for deep nesting");
        assert_eq!(h.len(), 64);
        assert!(h.chars().all(|c| c.is_ascii_hexdigit()));
    }
}
```
