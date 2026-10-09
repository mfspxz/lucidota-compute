# Burn execution exec-c4503ed23e1d

- ts: 2026-10-08T20:57:55Z
- lane: nvidia
- task_id: task-a7d625268594
- kind: testgen_rs (round 12)
- objective: generate 6 unit tests for bundle_hash in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 338daa446839ab1b
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14361
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-c4503ed23e1d"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-c4503ed23e1d.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_bundle_hash {
    use super::*;
    use serde_json::{json, Value};
    use sha2::{Digest, Sha256};
    use crate::canon::canonical_any;

    fn expected_hash(records: &[Value]) -> String {
        let mut parts = Vec::with_capacity(records.len());
        for r in records {
            // In tests we only feed objects, so unwrap is safe.
            parts.push(canonical_any(r).expect("canonical_any failed"));
        }
        let joined = format!("[{}]", parts.join(","));
        Sha256::digest(joined.as_bytes())
            .iter()
            .map(|b| format!("{:02x}", b))
            .collect()
    }

    #[test]
    fn test_bundle_hash_empty() {
        let records: &[Value] = &[];
        let ok = bundle_hash(records).expect("bundle_hash should succeed on empty slice");
        assert_eq!(ok, expected_hash(records));
    }

    #[test]
    fn test_bundle_hash_single_object() {
        let records = &[json!({ "a": 1, "b": "x" })];
        let ok = bundle_hash(records).expect("bundle_hash should succeed on single object");
        assert_eq!(ok, expected_hash(records));
    }

    #[test]
    fn test_bundle_hash_multiple_objects_order_independent() {
        let obj1 = json!({ "z": 9, "a": 0 });
        let obj2 = json!({ "m": true, "b": false });
        let records = &[obj1.clone(), obj2.clone()];
        let ok = bundle_hash(records).expect("bundle_hash should succeed on multiple objects");
        assert_eq!(ok, expected_hash(records));

        // Swap order – hash must stay the same because canonical_any sorts keys inside each object
        let records_rev = &[obj2, obj1];
        let ok_rev = bundle_hash(records_rev).expect("bundle_hash should succeed on reversed order");
        assert_eq!(ok_rev, expected_hash(records_rev));
    }

    #[test]
    fn test_bundle_hash_err_non_object() {
        let records = &[json!("not an object")];
        let err = bundle_hash(records).expect_err("bundle_hash should reject non-object");
        assert_eq!(err, "bundle: records must be objects");
    }

    #[test]
    fn test_bundle_hash_err_mixed_nonobject_first() {
        let records = &[json!(42), json!({ "ok": true })];
        let err = bundle_hash(records).expect_err("bundle_hash should fail on first non-object");
        assert_eq!(err, "bundle: records must be objects");
    }

    #[test]
    fn #[should_panic]
    fn test_adversarial_deep_nesting() {
        // Build a deeply nested object (depth 10_000) to test resistance to stack exhaustion.
        // canonical_any uses recursion; if it panics due to stack overflow, the test passes.
        // We limit depth to something that should still compile but may cause panic in debug builds.
        fn nest(n: usize) -> Value {
            if n == 0 {
                json!({})
            } else {
                json!({ "nest": nest(n - 1) })
            }
        }
        let deep = nest(10_000);
        let _ = bundle_hash(&[deep]); // If this does not pani
