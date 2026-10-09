# Burn execution exec-af185d1d727f

- ts: 2026-10-08T20:45:03Z
- lane: nvidia
- task_id: task-272216325fa0
- kind: testgen_rs (round 8)
- objective: generate 6 unit tests for create in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: cdee10d61169ea93
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 20806
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-af185d1d727f"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-af185d1d727f.txt

## Output excerpt

#[cfg(test)]
mod tests_create {
    use super::*;
    use serde_json::{Value, Map};

    fn make_entry(id: &str, claim_id: &str, hash: &str) -> Map<String, Value> {
        let mut m = Map::new();
        m.insert("id".to_string(), Value::String(id.to_string()));
        m.insert("claim_id".to_string(), Value::String(claim_id.to_string()));
        m.insert("hash".to_string(), Value::String(hash.to_string()));
        m
    }

    #[test]
    fn test_create_happy_single_record() {
        let claim_id = "c1";
        let entries = vec![make_entry("e1", claim_id, "h1")];
        let res = create(&entries, claim_id);
        assert!(res.is_ok(), "expected Ok, got {:?}", res);
        let bundle = res.unwrap();
        assert_eq!(bundle["claim_id"], Value::String(claim_id.to_string()));
        assert_eq!(bundle["record_count"], Value::Number(1.into()));
        assert_eq!(bundle["head_hash"], Value::String("h1".to_string()));
    }

    #[test]
    fn test_create_happy_multiple_records_prefix() {
        let claim_id = "mid";
        let entries = vec![
            make_entry("a", "other", "ha"),
            make_entry("b", claim_id, "hb"),
            make_entry("c", claim_id, "hc"),
            make_entry("d", "other", "hd"),
        ];
        let res = create(&entries, claim_id);
        assert!(res.is_ok());
        let bundle = res.unwrap();
        assert_eq!(bundle["record_count"], Value::Number(3.into()));
        assert_eq!(bundle["head_hash"], Value::String("hc".to_string()));
    }

    #[test]
    fn test_create_boundary_claim_at_last() {
        let claim_id = "last";
        let entries = vec![make_entry("x", "other", "hx"), make_entry("y", claim_id, "hy")];
        let res = create(&entries, claim_id);
        assert!(res.is_ok());
        let bundle = res.unwrap();
        assert_eq!(bundle["record_count"], Value::Number(2.into()));
        assert_eq!(bundle["head_hash"], Value::String("hy".to_string()));
    }

    #[test]
    fn test_create_error_unknown_claim() {
        let claim_id = "missing";
        let entries = vec![make_entry("e1", "other", "h1")];
        let res = create(&entries, claim_id);
        assert!(res.is_err());
        let err = res.unwrap_err();
        assert!(err.contains("unknown claim"));
    }

    #[test]
    fn test_create_error_no_records_for_claim() {
        let claim_id = "ghost";
        let entries = vec![
            make_entry("e1", "other", "h1"),
            make_entry("e2", "other", "h2"),
        ];
        let res = create(&entries, claim_id);
        assert!(res.is_err());
        let err = res.unwrap_err();
        assert!(err.contains("has no records"));
    }

    #[test]
    fn test_create_adversarial_malformed_input() {
        // Provide an entry where hash is not a string; this should still be handled
        // by the code (non‑string hash falls back to GENESIS) but we also give a
        // claim_id that does not appear to trigger the "no records" error.
        let claim_id = 
