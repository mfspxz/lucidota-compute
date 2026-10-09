# Burn execution exec-6f988cf8b3e7

- ts: 2026-10-08T20:58:05Z
- lane: nvidia
- task_id: task-6e9446cb51be
- kind: testgen_rs (round 12)
- objective: generate 6 unit tests for verify_bundle in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 688ae8bf54065db5
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19955
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-6f988cf8b3e7"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-6f988cf8b3e7.txt

## Output excerpt

#[cfg(test)]
mod tests_verify_bundle {
    use super::*;
    use crate::ledger::GENESIS;
    use serde_json::{json, Value, Map};

    fn make_bundle(
        claim_id: &str,
        records: Vec<Map<String, Value>>,
        bundle_hash: String,
        claim_status: Value,
    ) -> Value {
        json!({
            "bundle": BUNDLE_VERSION,
            "claim_id": claim_id,
            "records": records,
            "bundle_hash": bundle_hash,
            "claim_status": claim_status,
        })
    }

    #[test]
    fn happy_path_minimal() {
        let claim_id = "claim-1";
        let rec = Map::new();
        let records = vec![rec];
        let bundle_hash = bundle_hash(&records.iter()
            .map(|r| json!(r))
            .collect::<Vec<_>>()).expect("hash");
        let entries: Vec<Map<String, Value>> = records.clone();
        let _ = ledger::verify_chain(&entries).expect("chain ok");
        let claims = model::fold(&entries).expect("fold");
        let claim = claims.get(claim_id).expect("claim present");
        let overall = claim.overall().to_lowercase().replace(' ', "_");
        let status = json!({
            "implemented": claim.dims["implemented"].lower(),
            "deployed": claim.dims["deployed"].lower(),
            "proven": claim.dims["proven"].lower(),
            "overall": overall,
        });
        let bundle = make_bundle(claim_id, records, bundle_hash, status);
        assert!(verify_bundle(&bundle).is_ok());
    }

    #[test]
    fn happy_path_multiple_records() {
        let claim_id = "multi";
        let mut records = Vec::new();
        for i in 0..3 {
            let mut m = Map::new();
            m.insert("schema".to_string(), json!(1));
            m.insert("idx".to_string(), json!(i));
            records.push(m);
        }
        let bundle_hash = bundle_hash(&records.iter()
            .map(|r| json!(r))
            .collect::<Vec<_>>()).expect("hash");
        let entries: Vec<Map<String, Value>> = records.clone();
        let _ = ledger::verify_chain(&entries).expect("chain ok");
        let claims = model::fold(&entries).expect("fold");
        let claim = claims.get(claim_id).expect("claim present");
        let overall = claim.overall().to_lowercase().replace(' ', "_");
        let status = json!({
            "implemented": claim.dims["implemented"].lower(),
            "deployed": claim.dims["deployed"].lower(),
            "proven": claim.dims["proven"].lower(),
            "overall": overall,
        });
        let bundle = make_bundle(claim_id, records, bundle_hash, status);
        assert!(verify_bundle(&bundle).is_ok());
    }

    #[test]
    fn happy_path_boundary_empty_records() {
        let claim_id = "empty";
        let records: Vec<Map<String, Value>> = Vec::new();
        let bundle_hash = bundle_hash(&vec![]).expect("hash");
        let entries: Vec<Map<String, Value>> = Vec::new();
        let _ = ledger::verify_chain(&entries).expect("chain ok");
        let clai
