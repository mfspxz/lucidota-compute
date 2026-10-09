# Burn execution exec-19fed65eaecf

- ts: 2026-10-08T20:19:09Z
- lane: nvidia
- task_id: task-db932fcd1a5f
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for verify_bundle in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 00f51bf7cc407e42
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14004
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-19fed65eaecf"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-19fed65eaecf.txt

## Output excerpt

#[cfg(test)]
mod tests_verify_bundle {
    use super::*;
    use crate::ledger::*;
    use crate::model::*;
    use serde_json::json;

    fn build_bundle(
        claim_id: &str,
        records: Vec<serde_json::Value>,
        claim_status: serde_json::Value,
    ) -> serde_json::Value {
        let bundle_hash_val = bundle_hash(&records).expect("hash computation");
        json!({
            "bundle": BUNDLE_VERSION,
            "claim_id": claim_id,
            "records": records,
            "bundle_hash": bundle_hash_val,
            "claim_status": claim_status,
        })
    }

    #[test]
    fn happy_path_single_record() {
        let rec = json!({
            "schema": 1,
            "data": json!({ "implemented": true, "deployed": false, "proven": false })
        });
        let bundle = build_bundle(
            "claim-1",
            vec![rec],
            json!({
                "implemented": true,
                "deployed": false,
                "proven": false,
                "overall": "unknown"
            }),
        );
        let verdict = verify_bundle(&bundle).expect("valid bundle");
        assert_eq!(verdict.claim_id, "claim-1");
        assert_eq!(verdict.record_count, 1);
        assert_eq!(verdict.overall, "unknown");
    }

    #[test]
    fn happy_path_multiple_records() {
        let rec1 = json!({
            "schema": 1,
            "data": json!({ "implemented": true, "deployed": true, "proven": false })
        });
        let rec2 = json!({
            "schema": 1,
            "data": json!({ "implemented": false, "deployed": true, "proven": true })
        });
        let bundle = build_bundle(
            "claim-2",
            vec![rec1, rec2],
            json!({
                "implemented": true, // fold logic: OR? assume true if any true
                "deployed": true,
                "proven": true,
                "overall": "implemented"
            }),
        );
        let verdict = verify_bundle(&bundle).expect("valid bundle");
        assert_eq!(verdict.claim_id, "claim-2");
        assert_eq!(verdict.record_count, 2);
        assert_eq!(verdict.overall, "implemented");
    }

    #[test]
    fn boundary_empty_records() {
        let bundle = build_bundle(
            "claim-empty",
            vec![],
            json!({
                "implemented": false,
                "deployed": false,
                "proven": false,
                "overall": "unknown"
            }),
        );
        let verdict = verify_bundle(&bundle).expect("valid bundle with no records");
        assert_eq!(verdict.claim_id, "claim-empty");
        assert_eq!(verdict.record_count, 0);
        assert_eq!(verdict.overall, "unknown");
    }

    #[test]
    #[should_panic(expected = "bundle: missing field \"claim_id\"")]
    fn error_missing_claim_id() {
        let rec = json!({ "schema": 1, "data": {} });
        let bundle = json!({
            "bundle": BUNDLE_VERSION,
            "records": vec![rec]
