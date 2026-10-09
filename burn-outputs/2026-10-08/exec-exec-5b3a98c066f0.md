# Burn execution exec-5b3a98c066f0

- ts: 2026-10-08T20:13:07Z
- lane: nvidia
- task_id: task-d28b06dcfe7b
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for hash_record in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 6d5e6d027ecfa5f3
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 22685
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-5b3a98c066f0"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-5b3a98c066f0.txt

## Output excerpt

#[cfg(test)]
mod tests_hash_record {
    use super::*;
    use serde_json::json;

    #[test]
    fn hash_is_hex_string() {
        let v = json!({"a": 1});
        let h = hash_record(&v).unwrap();
        assert_eq!(h.len(), 64);
        assert!(h.chars().all(|c| c.is_ascii_hexdigit()));
    }

    #[test]
    fn hash_stable_across_order() {
        let v1 = json!({"b": 2, "a": 1});
        let v2 = json!({"a": 1, "b": 2});
        assert_eq!(hash_record(&v1).unwrap(), hash_record(&v2).unwrap());
    }

    #[test]
    fn hash_works_for_nested() {
        let v = json!({
            "list": [1, 2, {"x": "y"}],
            "obj": {"inner": null, "flag": true}
        });
        let h = hash_record(&v).unwrap();
        assert_eq!(h.len(), 64);
    }

    #[test]
    fn hash_rejects_floats() {
        let v = json!({"x": 1.5});
        assert!(hash_record(&v).is_err());
    }

    #[test]
    fn hash_rejects_nested_float() {
        let v = json!({"arr": [1, 2.0, 3]});
        assert!(hash_record(&v).is_err());
    }

    #[test]
    fn hash_handles_large_array() {
        let v = json!({
            "data": (0..100_000).map(|_| 0).collect::<Vec<i64>>()
        });
        let h = hash_record(&v).unwrap();
        assert_eq!(h.len(), 64);
    }
}
