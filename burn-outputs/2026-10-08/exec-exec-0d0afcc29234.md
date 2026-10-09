# Burn execution exec-0d0afcc29234

- ts: 2026-10-08T20:25:45Z
- lane: nvidia
- task_id: task-76adb1991c4b
- kind: testgen_rs (round 2)
- objective: generate 6 unit tests for verify_bundle in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 88361e328d047cc6
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 23087
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-0d0afcc29234"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-0d0afcc29234.txt

## Output excerpt

Internal reasoning: outline test cases, ensure they compile, use only std and crate items, avoid prose.

```rust
#[cfg(test)]
mod tests_verify_bundle {
    use super::*;
    use serde_json::{json, Value};

    fn make_record(schema: i64, claim_id: &str, extra: Value) -> Value {
        json!({
            "schema": schema,
            "claim_id": claim_id,
            "extra": extra
        })
    }

    #[test]
    fn test_valid_bundle_minimal() {
        let records = vec![make_record(1, "test", json!({}))];
        let bundle_hash = bundle_hash(&records).expect("hash");
        let bundle = json!({
            "bundle": BUNDLE_VERSION,
            "claim_id": "test",
            "records": records,
            "bundle_hash": bundle_hash,
            "claim_status": json!({
                "implemented": false,
                "deployed": false,
                "proven": false,
                "overall": "unknown"
            })
        });
        let res = verify_bundle(&bundle);
        assert!(res.is_ok(), "{:?}", res.err());
        let verdict = res.expect("ok");
        assert_eq!(verdict.claim_id, "test");
        assert_eq!(verdict.record_count, 1);
    }

    #[test]
    fn test_bundle_empty_records() {
        let records: Vec<Value> = vec![];
        let bundle_hash = bundle_hash(&records).expect("hash");
        let bundle = json!({
            "bundle": BUNDLE_VERSION,
            "claim_id": "dummy",
            "records": records,
            "bundle_hash": bundle_hash,
            "claim_status": json!({})
        });
        assert!(verify_bundle(&bundle).is_err());
    }

    #[test]
    fn test_bundle_wrong_version() {
        let records = vec![make_record(1, "test", json!({}))];
        let bundle_hash = bundle_hash(&records).expect("hash");
        let bundle = json!({
            "bundle": "0.0.0",
            "claim_id": "test",
            "records": records,
            "bundle_hash": bundle_hash,
            "claim_status": json!({})
        });
        assert!(verify_bundle(&bundle).is_err());
    }

    #[test]
    fn test_missing_claim_id() {
        let records = vec![make_record(1, "test", json!({}))];
        let bundle_hash = bundle_hash(&records).expect("hash");
        let bundle = json!({
            "bundle": BUNDLE_VERSION,
            "records": records,
            "bundle_hash": bundle_hash,
            "claim_status": json!({})
        });
        assert!(verify_bundle(&bundle).is_err());
    }

    #[test]
    fn test_unsupported_schema() {
        let records = vec![json!({
            "schema": 2,
            "claim_id": "test",
            "extra": json!({})
        })];
        let bundle_hash = bundle_hash(&records).expect("hash");
        let bundle = json!({
            "bundle": BUNDLE_VERSION,
            "claim_id": "test",
            "records": records,
            "bundle_hash": bundle_hash,
            "claim_status": json!({})
        });
        assert!(verify_bundle(&bundle).is_err()
