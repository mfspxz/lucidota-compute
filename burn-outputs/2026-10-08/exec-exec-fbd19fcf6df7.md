# Burn execution exec-fbd19fcf6df7

- ts: 2026-10-08T20:56:17Z
- lane: nvidia
- task_id: task-b05144ce4fb6
- kind: testgen_rs (round 11)
- objective: generate 6 unit tests for hash_record in cjson.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 202fb3d417c1b17d
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18589
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-fbd19fcf6df7"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-fbd19fcf6df7.txt

## Output excerpt

#[cfg(test)]
mod tests_hash_record {
    use super::*;
    use serde_json::{json, Map, Value};
    use sha2::{Digest, Sha256};

    fn expected_hash(v: &Value) -> Result<String, String> {
        let c = canonical(v)?;
        Ok(format!("{:02x}", Sha256::digest(c.as_bytes())))
    }

    #[test]
    fn hash_empty_object() {
        let v = json!({});
        assert_eq!(hash_record(&v).unwrap(), expected_hash(&v).unwrap());
    }

    #[test]
    fn hash_nested_mixed() {
        let v = json!({
            "arr": [1, 2, {"x": null}],
            "obj": {"a": 0, "b": false},
            "str": "hello\u{1F600}",
            "num": -42
        });
        assert_eq!(hash_record(&v).unwrap(), expected_hash(&v).unwrap());
    }

    #[test]
    fn hash_boundary_max_i64() {
        let v = json!({"max": i64::MAX});
        assert_eq!(hash_record(&v).unwrap(), expected_hash(&v).unwrap());
    }

    #[test]
    fn hash_error_float() {
        let v = json!({"pi": 3.14});
        assert!(hash_record(&v).is_err());
    }

    #[test]
    fn hash_error_float_in_array() {
        let v = json!({"bad": [1, 2.0, 3]});
        assert!(hash_record(&v).is_err());
    }

    #[test]
    fn hash_adversarial_deep_string() {
        let big = std::iter::repeat('x').take(10_000_000).collect::<String>();
        let v = json!({"payload": big});
        // Should not panic; canonicalization may fail due to size limits, but we expect a Result.
        let _ = hash_record(&v);
    }
}
