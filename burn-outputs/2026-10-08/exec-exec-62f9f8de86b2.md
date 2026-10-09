# Burn execution exec-62f9f8de86b2

- ts: 2026-10-08T20:35:21Z
- lane: nvidia
- task_id: task-41befc5f6f4b
- kind: testgen_rs (round 5)
- objective: generate 6 unit tests for create in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 494b86e4345cf034
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 20023
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-62f9f8de86b2"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-62f9f8de86b2.txt

## Output excerpt

#[cfg(test)]
mod tests_create {
    use super::*;
    use serde_json::{Value, Map, json};

    fn make_entry(id: &str, claim_id: Option<&str>, hash: Option<&str>) -> Map<String, Value> {
        let mut m = Map::new();
        m.insert("id".into(), Value::String(id.into()));
        if let Some(c) = claim_id {
            m.insert("claim_id".into(), Value::String(c.into()));
        }
        if let Some(h) = hash {
            m.insert("hash".into(), Value::String(h.into()));
        }
        m
    }

    #[test]
    fn test_create_single_record_happy() {
        let claim_id = "c1";
        let entry = make_entry("e1", Some(claim_id), Some(ledger::GENESIS));
        let res = create(&[entry], claim_id);
        assert!(res.is_ok());
        let bundle = res.unwrap();
        assert_eq!(bundle["claim_id"], Value::String(claim_id.into()));
        assert_eq!(bundle["record_count"], Value::Number(1.into()));
    }

    #[test]
    fn test_create_multiple_records_boundary() {
        let claim_id = "c2";
        let mut entries = Vec::new();
        entries.push(make_entry("e0", None, Some(ledger::GENESIS)));
        entries.push(make_entry("e1", Some(claim_id), Some(ledger::GENESIS)));
        entries.push(make_entry("e2", Some(claim_id), Some(ledger::GENESIS)));
        let res = create(&entries, claim_id);
        assert!(res.is_ok());
        let bundle = res.unwrap();
        assert_eq!(bundle["record_count"], Value::Number(3.into()));
        assert_eq!(bundle["head_hash"], Value::String(ledger::GENESIS.into()));
    }

    #[test]
    fn test_create_claim_not_found_error() {
        let claim_id = "missing";
        let entry = make_entry("e1", Some("other"), Some(ledger::GENESIS));
        let res = create(&[entry], claim_id);
        assert!(res.is_err());
        let err = res.unwrap_err();
        assert!(err.contains("unknown claim"));
    }

    #[test]
    fn test_create_no_records_for_claim_error() {
        let claim_id = "c3";
        let entry = make_entry("e1", None, Some(ledger::GENESIS));
        let res = create(&[entry], claim_id);
        assert!(res.is_err());
        let err = res.unwrap_err();
        assert!(err.contains("has no records"));
    }

    #[test]
    fn test_create_adversarial_malformed_entry() {
        let claim_id = "bad";
        let mut m = Map::new();
        m.insert("id".into(), Value::String(claim_id.into()));
        m.insert("hash".into(), Value::Number(123.into()));
        let res = create(&[m], claim_id);
        assert!(res.is_ok());
    }
}
