# Burn execution exec-95d272e3115d

- ts: 2026-10-08T20:58:12Z
- lane: nvidia
- task_id: task-510cd26befec
- kind: testgen_rs (round 12)
- objective: generate 6 unit tests for create in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: e1b3ef37ade30ce7
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 28325
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-95d272e3115d"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-95d272e3115d.txt

## Output excerpt

#[cfg(test)]
mod tests_create {
    use super::*;
    use serde_json::{json, Map, Value};

    fn make_entry(claim_id: &str, hash: &str) -> Map<String, Value> {
        let mut m = Map::new();
        m.insert("id".to_string(), json!(claim_id));
        m.insert("hash".to_string(), json!(hash));
        m
    }

    #[test]
    fn test_create_single_record() {
        let claim_id = "single";
        let entry = make_entry(claim_id, ledger::GENESIS);
        let entries = vec![entry];
        let manifest = create(&entries, claim_id).expect("create succeeded");
        assert_eq!(manifest["claim_id"], json!(claim_id));
        assert_eq!(manifest["record_count"], json!(1_i64));
        let bh = manifest["bundle_hash"].as_str().expect("bundle_hash string");
        let records = manifest["records"].as_array().expect("records array");
        let recomputed = bundle_hash(records).expect("bundle hash");
        assert_eq!(bh, &recomputed);
    }

    #[test]
    fn test_create_multiple_records_last_index() {
        let claim_id = "mid";
        let e1 = make_entry("other", ledger::GENESIS);
        let e2 = make_entry(claim_id, "hash2");
        let e3 = make_entry("other2", "hash3");
        let entries = vec![e1, e2, e3];
        let manifest = create(&entries, claim_id).expect("create succeeded");
        assert_eq!(manifest["record_count"], json!(2_i64));
        assert_eq!(manifest["head_hash"].as_str().unwrap(), "hash2");
    }

    #[test]
    fn test_create_claim_at_end() {
       
