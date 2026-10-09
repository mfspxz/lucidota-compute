# Burn execution exec-e48978e273be

- ts: 2026-10-08T20:48:18Z
- lane: nvidia
- task_id: task-abfca8812a6a
- kind: testgen_rs (round 9)
- objective: generate 6 unit tests for verify_bundle in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: e160a64ae840c374
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 20088
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-e48978e273be"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-e48978e273be.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_verify_bundle {
    use super::{verify_bundle, bundle_hash, BundleVerdict};
    use serde_json::{json, Value, Map};

    fn make_record(schema: i64) -> Value {
        json!({ "schema": schema })
    }

    fn valid_bundle(claim_id: &str, records: Vec<Value>, claim_status: Value) -> Value {
        let recomputed = bundle_hash(&records).expect("failed to compute bundle hash");
        json!({
            "bundle": super::BUNDLE_VERSION,
            "claim_id": claim_id,
            "records": records,
            "bundle_hash": recomputed,
            "claim_status": claim_status
        })
    }

    #[test]
    fn test_verify_bundle_valid_minimal() {
        let records = vec![make_record(1)];
        let status = json!({
            "implemented": false,
            "deployed": false,
            "proven": false,
            "overall": "unimplemented"
        });
        let bundle = valid_bundle("claim-1", records, status);
        let verdict = verify_bundle(&bundle).expect("bundle should verify");
        assert_eq!(verdict.claim_id, "claim-1");
        assert_eq!(verdict.record_count, 1);
        assert_eq!(verdict.overall, "unimplemented");
    }

    #[test]
    fn test_verify_bundle_valid_multiple_records() {
        let records = vec![make_record(1), make_record(1), make_record(1)];
        let status = json!({
            "implemented": true,
            "deployed": true,
            "proven": true,
            "overall": "implemented"
        });
        let bundle = valid_bundle("claim-multi", records, status);
        let verdict = verify_bundle(&bundle).expect("bundle should verify");
        assert_eq!(verdict.claim_id, "claim-multi");
        assert_eq!(verdict.record_count, 3);
        assert_eq!(verdict.overall, "implemented");
    }

    #[test]
    fn test_verify_bundle_boundary_single_record() {
        // Boundary: exactly one record (minimum non‑empty array)
        let records = vec![make_record(1)];
        let status = json!({ "implemented": false, "deployed": false, "proven": true, "overall": "proven" });
        let bundle = valid_bundle("boundary", records, status);
        let verdict = verify_bundle(&bundle).expect("bundle should verify");
        assert_eq!(verdict.record_count, 1);
        assert_eq!(verdict.overall, "proven");
    }

    #[test]
    fn test_verify_bundle_error_wrong_version() {
        let mut bundle = valid_bundle("bad-ver", vec![make_record(1)], json!({}));
        bundle["bundle"] = json!("9.9.9"); // unsupported version
        let err = verify_bundle(&bundle).expect_err("should reject wrong version");
        assert!(err.contains("unsupported version"));
    }

    #[test]
    fn test_verify_bundle_error_bundle_hash_mismatch() {
        let mut bundle = valid_bundle("hash-bad", vec![make_record(1)], json!({}));
        // Tamper with the stated hash
        let stated = bundle["bundle_hash"].as_str().unwrap();
        bundle["bundle_hash"] = json!(format!("{}
