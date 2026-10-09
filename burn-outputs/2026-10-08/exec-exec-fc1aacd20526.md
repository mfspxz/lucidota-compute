# Burn execution exec-fc1aacd20526

- ts: 2026-10-08T21:01:30Z
- lane: nvidia
- task_id: task-b69616c9a4a1
- kind: testgen_rs (round 13)
- objective: generate 6 unit tests for create in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 2b69b56c0d8aa27c
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 30696
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-fc1aacd20526"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-fc1aacd20526.txt

## Output excerpt

#[cfg(test)]
mod tests_create {
    use super::*;
    use serde_json::{json, Map, Value};

    fn entry(id: &str, claim_id: &str, hash: &str) -> Map<String, Value> {
        let mut m = Map::new();
        m.insert("id".to_string(), json!(id));
        m.insert("claim_id".to_string(), json!(claim_id));
        m.insert("hash".to_string(), json!(hash));
        m
    }

    #[test]
    fn test_create_happy_single_record() {
        let claim_id = "claim_a";
        let entries = vec![entry("e1", claim_id, "hash_a")];
        let res = create(&entries, claim_id);
        assert!(res.is_ok());
        let bundle = res.unwrap();
        assert_eq!(bundle["claim_id"], json!(claim_id));
        assert_eq!(bundle["record_count"], json!(1i64));
        assert_eq!(bundle["head_hash"], json!("hash_a"));
        assert!(bundle.get("bundle_hash").is_some());
    }

    #[test]
    fn test_create_happy_multiple_records_last() {
        let claim_id = "claim_b";
        let entries = vec![
            entry("e1", claim_id, "h1"),
            entry("e2", "other", "h2"),
            entry("e3", claim_id, "h3"),
        ];
        let res = create(&entries, claim_id);
        assert!(res.is_ok());
        let bundle = res.unwrap();
        assert_eq!(bundle["record_count"], json!(3i64));
        assert_eq!(bundle["head_hash"], json!("h3"));
    }

    #[test]
    fn test_create_boundary_missing_hash_defaults_to_genesis() {
        let claim_id = "claim_c";
        let mut e = Map::new();
        e.insert("id".to_string(), json!("e1"));
        e.insert("claim_id".to_string(), json!(claim_id));
        // no hash field
        let entries = vec![e];
        let res = create(&entries, claim_id);
        assert!(res.is_ok());
        let bundle = res.unwrap();
        assert_eq
