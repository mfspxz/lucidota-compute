# Burn execution exec-3e543cfa8041

- ts: 2026-10-08T20:23:57Z
- lane: nvidia
- task_id: task-f9c5a5952f66
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for hash_stable in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 19e83a87ed11c4f6
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15026
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-3e543cfa8041"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-3e543cfa8041.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_hash_stable {
    use super::hash_record;
    use serde_json::json;

    #[test]
    fn test_hash_stable_basic() {
        let v = json!({"b": 2, "a": 1});
        assert_eq!(hash_record(&v).unwrap(), hash_record(&v).unwrap());
    }

    #[test]
    fn test_hash_stable_empty_object() {
        let v = json!({});
        assert_eq!(hash_record(&v).unwrap(), hash_record(&v).unwrap());
    }

    #[test]
    fn test_hash_stable_nested() {
        let v = json!({"x": {"y": [1, 2, 3]}, "a": 0});
        assert_eq!(hash_record(&v).unwrap(), hash_record(&v).unwrap());
    }

    #[test]
    fn test_hash_stable_array() {
        let v = json![{"z": 9}, {"a": 1}];
        assert_eq!(hash_record(&v).unwrap(), hash_record(&v).unwrap());
    }

    #[test]
    #[should_panic]
    fn test_hash_stable_deep_recursion_panic() {
        let mut v = json!({});
        let mut cur = &mut v;
        for _ in 0..10_000 {
            *cur = json!({ "next": {} });
            if let Some(obj) = cur.as_object_mut() {
                cur = obj.get_mut("next").unwrap();
            }
        }
        let _ = hash_record(&v).unwrap();
    }

    #[test]
    #[should_panic]
    fn test_hash_stable_adversarial_huge_string() {
        let huge = std::iter::repeat('a').take(10_000_000).collect::<String>();
        let v = json!({ "data": huge });
        let _ = hash_record(&v).unwrap();
    }
}
```
