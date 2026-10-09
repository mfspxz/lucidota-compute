# Burn execution exec-3d014d708d2d

- ts: 2026-10-08T21:04:40Z
- lane: nvidia
- task_id: task-76c0a1b34bc5
- kind: testgen_rs (round 14)
- objective: generate 6 unit tests for create in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 9afd427f3f521200
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 23493
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-3d014d708d2d"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-3d014d708d2d.txt

## Output excerpt

#[cfg(test)]
mod tests_create {
    use super::*;
    use serde_json::{Value, Map, json};

    fn make_entry(id: &str, claim_id: &str, hash: &str) -> Map<String, Value> {
        let mut m = Map::new();
        m.insert("id".to_string(), json!(id));
        m.insert("claim_id".to_string(), json!(claim_id));
        m.insert("hash".to_string(), json!(hash));
        m
    }

    #[test]
    fn test_create_happy_path() {
        let entries = vec![
            make_entry("e1", "c1", "h1"),
            make_entry("e2", "c1", "h2"),
        ];
        let res = create(&entries, "c1");
        assert!(res.is_ok());
        let bundle = res.unwrap();
        assert_eq!(bundle["claim_id"], json!("c1"));
        assert_eq!(bundle["record_count"], json!(2));
        let verdict = verify_bundle(&bundle).expect("bundle should verify");
        assert_eq!(verdict.claim_id, "c1");
        assert_eq!(verdict.record_count, 2);
    }

    #[test]
    fn test_create_boundary_single_record() {
        let entries = vec![make_entry("only", "cX", "hashX")];
        let res = create(&entries, "cX");
        assert!(res.is_ok());
        let bundle = res.unwrap();
        assert_eq!(bundle["record_count"], json!(1));
        assert_eq!(bundle["head_hash"], json!("hashX"));
    }

    #[test]
    fn test_create_boundary_multiple_claims() {
        let entries = vec![
            make_entry("a", "c1", "ha"),
            make_entry("b", "c2", "hb"),
            make_entry("c", "c1", "hc"),
        ];
        let res = create(&entries, "c1");
        assert!(res.is_ok());
        let bundle = res.unwrap();
        assert_eq!(bundle["record_count"], json!(3));
        assert_eq!(bundle["head_hash"], json!("hc"));
    }

    #[test]
    fn test_create_error_unknown_claim() {
        let entries = vec![make_entry("e1", "c1", "h1")];
        let res = create(&entries, "unknown");
        assert!(res.is_err());
        let err = res.unwrap_err();
        assert!(err.contains("unknown claim"));
    }

    #[test]
    fn test_create_error_no_records_for_claim() {
        let entries = vec![make_entry("e1", "other", "h1")];
        let res = create(&entries, "c1");
        assert!(res.is_err());
        let err = res.unwrap_err();
        assert!(err.contains("has no records"));
    }

    #[test]
    fn test_create_adversarial_malformed_entries() {
        // Non‑string id causes `mine` to be false → no matching record
        let mut bad = Map::new();
        bad.insert("id".to_string(), json!(123));
        bad.insert("claim_id".to_string(), json!("c1"));
        bad.insert("hash".to_string(), json!("h1"));
        let entries = vec![bad];
        let res = create(&entries, "c1");
        assert!(res.is_err());
        let err = res.unwrap_err();
        assert!(err.contains("has no records"));
        // If somehow Ok, ensure verification rejects malformed bundle
        if let Ok(bundle) = res {
            let err = verify_bundle(&bundle).unwrap_err();
            assert!(e
