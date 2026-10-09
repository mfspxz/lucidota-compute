# Burn execution exec-a90536df454e

- ts: 2026-10-08T20:33:45Z
- lane: nvidia
- task_id: task-9921d1a55ab3
- kind: testgen_rs (round 4)
- objective: generate 6 unit tests for hash_stable in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 6b45f4028fb3ac0c
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 22478
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-a90536df454e"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-a90536df454e.txt

## Output excerpt

#[cfg(test)]
mod tests_hash_stable {
    use super::hash_record;

    #[test]
    fn test_hash_stable_basic() {
        let v = json!({"b": 2, "a": 1});
        assert_eq!(hash_record(&v).unwrap(), hash_record(&v).unwrap());
    }

    #[test]
    fn test_hash_stable_order_independence() {
        let v1 = json!({"a": 1, "b": 2});
        let v2 = json!({"b": 2, "a": 1});
        assert_eq!(hash_record(&v1).unwrap(), hash_record(&v2).unwrap());
    }

    #[test]
    fn test_hash_stable_nested() {
        let v = json!({"x": {"y": [1, 2, 3], "z": null}, "a": 5});
        assert_eq!(hash_record(&v).unwrap(), hash_record(&v).unwrap());
    }

    #[test]
    fn test_hash_stable_error_non_object() {
        let v = json!([1, 2, 3]); // array
        assert!(hash_record(&v).is_err());
    }

    #[test]
    fn test_hash_stable_error_scalar() {
        let v = json!(42); // number
        assert!(hash_record(&v).is_err());
    }

    #[test]
    fn test_adversarial_deep_nesting() {
        let mut v = json!({});
        let mut cur = &mut v;
        for _ in 0..1000 {
            if let Some(map) = cur.as_object_mut() {
                map.insert("a".to_string(), json!({}));
                if let Some(val) = map.get_mut("a") {
                    cur = val;
                } else {
                    break;
                }
            } else {
                break;
            }
        }
        assert!(hash_record(&v).is_ok());
    }
}
