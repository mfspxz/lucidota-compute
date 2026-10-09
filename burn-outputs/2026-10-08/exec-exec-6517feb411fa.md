# Burn execution exec-6517feb411fa

- ts: 2026-10-08T20:51:56Z
- lane: nvidia
- task_id: task-df5024105c82
- kind: testgen_rs (round 10)
- objective: generate 6 unit tests for create in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: c8800987533fa913
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 45367
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-6517feb411fa"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-6517feb411fa.txt

## Output excerpt

#[cfg(test)]
mod tests_create {
    use super::*;
    use serde_json::{json, Value, Map};
    use std::panic;

    fn make_entry(id: &str, claim_id: &str, hash: &str) -> Map<String, Value> {
        let mut m = Map::new();
        m.insert("id".to_string(), json!(id));
        m.insert("claim_id".to_string(), json!(claim_id));
        m.insert("hash".to_string(), json!(hash));
        m
    }

    #[test]
    fn test_create_single_record() {
        let claim_id = "claim1";
        let entry = make_entry("rec1", claim_id, "hash1");
        let entries = vec![entry];
        let res = create(&entries, claim_id);
        assert!(res.is_ok());
        let bundle = res.unwrap();
        assert_eq!(bundle["claim_id"], json!(claim_id));
        assert_eq!(bundle["record_count"], json!(1_i64));
        assert_eq!(bundle["head_hash"], json!("hash1"));
    }

    #[test]
    fn test_create_multiple_records_boundary() {
        let claim_id = "claim2";
        let mut entries = Vec::new();
        for i in 0..5 {
            entries.push(make_entry(&format!("rec{}", i), claim_id, &format!("hash{}", i)));
        }
        let res = create(&entries, claim_id);
        assert!(res.is_ok());
        let bundle = res.unwrap();
        assert_eq!(bundle["record_count"], json!(5_i64));
        assert_eq!(bundle["head_hash"], json!("hash4"));
    }

    #[test]
    fn test_create_claim_id_in_claim_id_field() {
        let claim_id = "claim3";
        let mut entry = Map::new();
        entry.insert("id".to_string(), json!("other"));
        entry.insert("claim_id".to_string(), json!(claim_id));
        entry.insert("hash".to_string(), json!("hashX"));
        let entries = vec![entry];
        let res = create(&entries, claim_id);
        assert!(res.is_ok());
        let bundle = res.unwrap();
        assert_eq!(bundle["record_count"], json!(1_i64));
    }

    #[test]
    fn test_create_unknown_claim_error() {
        let claim_id = "missing";
        let entry = make_entry("rec1", "other", "hash1");
        let entries = vec![entry];
        let res = create(&entries, claim_id);
        assert!(res.is_err());
        let err = res.unwrap_err();
        assert!(err.contains("unknown claim"));
    }

    #[test]
    fn test_create_semantic_fold_error() {
        let claim_id = "claim4";
        let mut entry = Map::new();
        entry.insert("id".to_string(), json!("rec1"));
        entry.insert("claim_id".to_string(), json!(claim_id));
        entry.insert("hash".to_string(), json!("hash1"));
        let entries = vec![entry];
        let res = create(&entries, claim_id);
        assert!(res.is_err());
        let err = res.unwrap_err();
        assert!(err.contains("semantics:"));
    }

    #[test]
    fn test_create_adversarial_missing_dims_panic() {
        let claim_id = "claim5";
        let mut entry = Map::new();
        entry.insert("id".to_string(), json!("rec1"));
        entry.insert("claim_id".to_string(), json!(claim_id));
        entry.insert("h
