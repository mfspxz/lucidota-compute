# Burn execution exec-bd481f488953

- ts: 2026-10-08T20:22:38Z
- lane: nvidia
- task_id: task-737fbf3b8206
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for hash_record in canon.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 7539572e10a396a9
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18801
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-bd481f488953"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-bd481f488953.txt

## Output excerpt

Internal reasoning: Need to write six tests for hash_record: three happy-path (stability, empty object, nested/large int), two error-path (float, non-integer number), one adversarial (deep nesting to check resource safety). Use std, crate items, serde_json::json, sha2 for computing expected hash if needed. Ensure each test is self-contained and compiles.

[BEGIN TESTS]
```rust
#[cfg(test)]
mod tests_hash_record {
    use super::*;
    use serde_json::json;
    use sha2::{Digest, Sha256};

    #[test]
    fn hash_stable_empty() {
        let v = json!({});
        let h1 = hash_record(&v).expect("hash empty");
        let h2 = hash_record(&v).expect("hash empty");
        assert_eq!(h1, h2);
    }

    #[test]
    fn hash_nested_and_array() {
        let v = json!({
            "arr": [1, 2, {"x": 10}],
            "obj": {"b": 2, "a": 1}
        });
        let h = hash_record(&v).expect("hash nested");
        // recompute expected hash via canonical + sha2
        let canon = canonical(&v).expect("canonical nested");
        let expected: String = Sha256::digest(canon.as_bytes())
            .iter()
            .map(|b| format!("{:02x}", b))
            .collect();
        assert_eq!(h, expected);
    }

    #[test]
    fn hash_large_integer() {
        let v = json!({"big": 9_223_372_036_854_775_807i64}); // i64::MAX
        let h = hash_record(&v).expect("hash large int");
        let canon = canonical(&v).expect("canonical large int");
        let expected: String = Sha256::digest(canon.as_bytes())
            .iter()
            .map(|b| format!("{:02x}", b))
            .collect();
        assert_eq!(h, expected);
    }

    #[test]
    fn hash_err_on_float() {
        let v = json!({"x": 1.5});
        assert!(hash_record(&v).is_err());
    }

    #[test]
    fn hash_err_on_non_integer_number() {
        // serde_json::json! preserves fractional part; canonical rejects non-integers
        let v = json!({"y": 0.3333333333333333});
        assert!(hash_record(&v).is_err());
    }

    #[test]
    #[should_panic = false] // ensure no panic, just returns Err or Ok
    fn hash_adversarial_deep_nesting() {
        let mut v = json!({});
        const DEPTH: usize = 10_000;
        for _ in 0..DEPTH {
            v = json!({"level": v});
        }
        // Should not panic; either Ok or Err (if limits exceeded)
        let _ = hash_record(&v);
    }
}
```[END TESTS]
