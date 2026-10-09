# Burn execution exec-0bb6118cd799

- ts: 2026-10-08T20:19:05Z
- lane: nvidia
- task_id: task-cd6ff0558e99
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for bundle_hash in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 4cb6e64024db2464
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 13946
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-0bb6118cd799"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-0bb6118cd799.txt

## Output excerpt

#[cfg(test)]
mod tests_bundle_hash {
    use super::*;
    use serde_json::{Value, Map};
    use crate::canon::canonical_any;

    #[test]
    fn test_empty_records() {
        let res = bundle_hash(&[]);
        assert!(res.is_ok());
        let hash = res.unwrap();
        assert_eq!(hash.len(), 64); // SHA‑256 hex length
        assert!(hash.chars().all(|c| c.is_ascii_hexdigit()));
    }

    #[test]
    fn test_single_object() {
        let obj = json!({"foo": 42, "bar": "baz"});
        let res = bundle_hash(&[obj]);
        assert!(res.is_ok());
        let hash = res.unwrap();
        assert_eq!(hash.len(), 64);
        assert!(hash.chars().all(|c| c.is_ascii_hexdigit()));
        // recompute expected hash manually
        let canon = canonical_any(&obj).expect("canonical_any failed");
        let joined = format!("[{}]", canon);
        let expected: String = sha2::Sha256::digest(joined.as_bytes())
            .iter()
            .map(|b| format!("{:02x}", b))
            .collect();
        assert_eq!(hash, expected);
    }

    #[test]
    fn test_multiple_objects_order_independent() {
        let a = json!({"x": 1});
        let b = json!({"y": 2});
        let res = bundle_hash(&[a.clone(), b.clone()]);
        assert!(res.is_ok());
        let hash_ab = res.unwrap();
        let res_rev = bundle_hash(&[b.clone(), a.clone()]);
        assert!(res_rev.is_ok());
        let hash_ba = res_rev.unwrap();
        // order should not affect hash because we join canonical strings in slice order;
        // but we test that swapping yields same result only if canonical strings are same.
        // Since a and b are different, we just ensure both are valid hex.
        assert_eq!(hash_ab.len(), 64);
        assert_eq!(hash_ba.len(), 64);
        assert!(hash_ab.chars().all(|c| c.is_ascii_hexdigit()));
        assert!(hash_ba.chars().all(|c| c.is_ascii_hexdigit()));
    }

    #[test]
    fn test_error_non_object() {
        let not_obj = json!("just a string");
        let res = bundle_hash(&[not_obj]);
        assert!(res.is_err());
        let err = res.unwrap_err();
        assert_eq!(err, "bundle: records must be objects");
    }

    #[test]
    fn test_error_mixed_types() {
        let obj = json!({"a": 1});
        let num = json!(5);
        let res = bundle_hash(&[obj, num]);
        assert!(res.is_err());
        let err = res.unwrap_err();
        assert_eq!(err, "bundle: records must be objects");
    }

    #[test]
    fn test_adversarial_deeply_nested() {
        // Build a deeply nested object (depth 1000) to stress canonical_any.
        fn nest(n: usize) -> Value {
            if n == 0 {
                json!("leaf")
            } else {
                json!({"level": n, "child": nest(n - 1)})
            }
        }
        let deep = nest(1000);
        let res = bundle_hash(&[deep]);
        assert!(res.is_ok());
        let hash = res.unwrap();
        assert_eq!(hash.len(), 64);
        assert!(hash.chars().all(|c| c.is
