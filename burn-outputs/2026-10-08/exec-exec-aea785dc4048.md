# Burn execution exec-aea785dc4048

- ts: 2026-10-08T21:08:11Z
- lane: nvidia
- task_id: task-6f75777dfa3b
- kind: testgen_rs (round 15)
- objective: generate 6 unit tests for verify_bundle in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 0da0592610302182
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 32397
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-aea785dc4048"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-aea785dc4048.txt

## Output excerpt

#[cfg(test)]
mod tests_verify_bundle {
    use super::*;
    use crate::ledger::GENESIS;
    use serde_json::json;

    fn make_bundle(
        claim_id: &str,
        records: Vec<serde_json::Value>,
        bundle_hash: Option<String>,
        claim_status: Option<serde_json::Value>,
    ) -> serde_json::Value {
        let mut m = serde_json::Map::new();
        m.insert("bundle".to_string(), json!(BUNDLE_VERSION));
        m.insert("claim_id".to_string(), json!(claim_id));
        m.insert("records".to_string(), json!(records));
        if let Some(h) = bundle_hash {
            m.insert("bundle_hash".to_string(), json!(h));
        }
        if let Some(s) = claim_status {
            m.insert("claim_status".to_string(), s);
        }
        json!(m)
    }

    #[test]
    fn test_valid_bundle_single_record() {
        let records = vec![GENESIS.clone()];
        let recomputed_hash = bundle_hash(&records).expect("hash");
        let entries: Vec<_> = records.iter()
            .map(|r| r.as_object().unwrap().clone())
            .collect();
        let claims = model::fold(&entries).expect("fold");
        let claim_id = GENESIS["claim_id"].as_str().unwrap();
        let claim = claims.get(claim_id).expect("claim");
        let overall = claim.overall().to_lowercase().replace(' ', "_");
        let status = json!({
            "implemented": claim.dims["implemented"].lower(),
            "deployed": claim.dims["deployed"].lower(),
            "proven": claim.dims["proven"].lower(),
            "overall": overall,
        });
        let bundle = make_bundle(claim_id, records, Some(recomputed_hash), Some(status));
        let verdict = verify_bundle(&bundle).expect("verify");
        assert_eq!(verdict.claim_id, claim_id);
        assert_eq!(verdict.record_count, 1);
        assert_eq!(verdict.overall, overall);
    }

    #[test]
    fn test_valid_bundle_multiple_records() {
        let rec2 = json!({
            "schema": 1i64,
            "claim_id": "other",
            "dims": {
                "implemented": json!("partial"),
                "deployed": json!("none"),
                "proven": json!("none")
            }
        });
        let records = vec![GENESIS.clone(), rec2];
        let recomputed_hash = bundle_hash(&records).expect("hash");
        let entries: Vec<_> = records.iter()
            .map(|r| r.as_object().unwrap().clone())
            .collect();
        let claims = model::fold(&entries).expect("fold");
        let claim_id = GENESIS["claim_id"].as_str().unwrap();
        let claim = claims.get(claim_id).expect("claim");
        let overall = claim.overall().to_lowercase().replace(' ', "_");
        let status = json!({
            "implemented": claim.dims["implemented"].lower(),
            "deployed": claim.dims["deployed"].lower(),
            "proven": claim.dims["proven"].lower(),
            "overall": overall,
        });
        let bundle = make_bundle(claim_id, records, Some(recomputed_hash), Some(st
