# Burn execution exec-f9cd750e1174

- ts: 2026-10-08T21:08:10Z
- lane: nvidia
- task_id: task-d3808ca04fb2
- kind: testgen_rs (round 15)
- objective: generate 6 unit tests for hash_record in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 8e07971f537a71b0
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19744
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-f9cd750e1174"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-f9cd750e1174.txt

## Output excerpt

#[cfg(test)]
mod tests_hash_record {
    use super::*;
    use serde_json::{Value, Map};
    use sha2::{Digest, Sha256};

    #[test]
    fn hash_empty_object() {
        let v = json!({});
        let hash = hash_record(&v).expect("hash empty object");
        let canon = canonical(&v).expect("canonical empty object");
        let expected: String = Sha256::digest(canon.as_bytes())
            .iter()
            .map(|b| format!("{:02x}", b))
            .collect();
        assert_eq!(hash, expected);
    }

    #[test]
    fn hash_nested_object() {
        let v = json!({"x": {"a": 1, "b": [2, 3]}, "y": null});
        let hash = hash_record(&v).expect("hash nested object");
        let canon = canonical(&v).expect("canonical nested object");
        let expected: String = Sha256::digest(canon.as_bytes())
            .iter()
            .map(|b| format!("{:02x}", b))
            .collect();
        assert_eq!(hash, expected);
    }

    #[test]
    fn hash_array_primitives() {
        let v = json!([true, false, null, 42, "hello"]);
        let hash = hash_record(&v).expect("hash array");
        let canon = canonical(&v).expect("canonical array");
        let expected: String = Sha256::digest(canon.as_bytes())
            .iter()
            .map(|b| format!("{:02x}", b))
            .collect();
        assert_eq!(hash, expected);
    }

    #[test]
    fn hash_rejects_float() {
        let v = json!({"pi": 3.14});
        assert!(hash_record(&v).is_err());
    }

    #[test]
    fn hash_rejects_float_in_array() {
        let v = json!([1, 2.5, 3]);
        assert!(hash_record(&v).is_err());
    }

    #[test]
    #[should_panic]
    fn hash_adversarial_deep_nesting() {
        let mut cur = Value::Object(Map::new());
        for _ in 0..2000 {
            let mut m = Map::new();
            m.insert("n".to_string(), cur);
            cur = Value::Object(m);
        }
        let v = cur;
        let _ = hash_record(&v);
    }
}
