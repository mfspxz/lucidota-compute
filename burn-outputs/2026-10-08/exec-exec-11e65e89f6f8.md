# Burn execution exec-11e65e89f6f8

- ts: 2026-10-08T20:22:26Z
- lane: nvidia
- task_id: task-3a039f236f46
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for create in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 6fa741ae35086013
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19288
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-11e65e89f6f8"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-11e65e89f6f8.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_create {
    use super::*;
    use crate::ledger;
    use serde_json::{json, Map, Value};

    /// Helper to build a basic ledger entry.
    fn make_entry(id: &str, claim_id: &str, prev_hash: &str) -> Map<String, Value> {
        let mut m = Map::new();
        m.insert("id".to_string(), json!(id));
        m.insert("claim_id".to_string(), json!(claim_id));
        m.insert("hash".to_string(), json!(prev_hash));
        m
    }

    #[test]
    fn happy_path_single_record() {
        let entries = vec![make_entry("e1", "claim1", ledger::GENESIS)];
        let res = create(&entries, "claim1");
        assert!(res.is_ok());
        let bundle = res.unwrap();
        assert_eq!(bundle["claim_id"], json!("claim1"));
        assert_eq!(bundle["record_count"], json!(1));
    }

    #[test]
    fn happy_path_multiple_records() {
        let entries = vec![
            make_entry("e1", "claim1", ledger::GENESIS),
            make_entry("e2", "claim1", "hash1"),
            make_entry("e3", "other", "hash2"),
        ];
        let res = create(&entries, "claim1");
        assert!(res.is_ok());
        let bundle = res.unwrap();
        assert_eq!(bundle["record_count"], json!(2)); // up to last claim1 record (index 1)
        assert_eq!(bundle["head_hash"], json!("hash1"));
    }

    #[test]
    fn boundary_claim_not_found() {
        let entries = vec![make_entry("e1", "other", ledger::GENESIS)];
        let res = create(&entries, "missing");
        assert_eq!(res.unwrap_err(), "unknown claim missing");
    }

    #[test]
    fn error_path_no_records_for_claim() {
        let entries = vec![
            make_entry("e1", "other", ledger::GENESIS),
            make_entry("e2", "other", "hash1"),
        ];
        let res = create(&entries, "claim1");
        assert_eq!(res.unwrap_err(), "claim claim1 has no records");
    }

    #[test]
    fn error_path_invalid_chain() {
        // Construct entries where the hash chain is deliberately broken.
        let mut e1 = Map::new();
        e1.insert("id".to_string(), json!("e1"));
        e1.insert("claim_id".to_string(), json!("claim1"));
        e1.insert("hash".to_string(), json!("bad_hash"));
        let mut e2 = Map::new();
        e2.insert("id".to_string(), json!("e2"));
        e2.insert("claim_id".to_string(), json!("claim1"));
        e2.insert("hash".to_string(), json!("also_bad"));
        let entries = vec![e1, e2];
        let res = create(&entries, "claim1");
        assert!(res.is_err()); // verify_chain should fail
    }

    #[test]
    fn adversarial_malformed_input() {
        // Supply entries with wrong types and missing fields to stress validation.
        let mut m = Map::new();
        m.insert("id".to_string(), json!(123));          // not a string
        m.insert("claim_id".to_string(), json!(null));   // null instead of string
        m.insert("hash".to_string(), json!(true));       // boolean instead of string
        let entries = vec![m];
      
