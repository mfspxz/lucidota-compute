# Burn execution exec-8d38d76ad5fb

- ts: 2026-10-08T20:48:19Z
- lane: nvidia
- task_id: task-44cecd923e08
- kind: testgen_rs (round 9)
- objective: generate 6 unit tests for create in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 815106926e98ed02
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21740
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-8d38d76ad5fb"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-8d38d76ad5fb.txt

## Output excerpt

#[cfg(test)]
mod tests_create {
    use super::*;
    use serde_json::{Map, Value};
    use crate::ledger::GENESIS;
    use crate::bundle::BUNDLE_VERSION;

    fn rec(id: Option<&str>, claim: Option<&str>, hash: Option<&str>) -> Map<String, Value> {
        let mut m = Map::new();
        if let Some(i) = id { m.insert("id".into(), json!(i)); }
        if let Some(c) = claim { m.insert("claim_id".into(), json!(c)); }
        if let Some(h) = hash { m.insert("hash".into(), json!(h)); }
        m
    }

    #[test]
    fn test_create_simple_success() {
        let claim = "c1";
        let entries = vec![rec(Some(claim), None, Some("h1"))];
        let res = create(&entries, claim);
        assert!(res.is_ok());
        let m = res.unwrap().as_object().expect("manifest object");
        assert_eq!(m["bundle"], json!(BUNDLE_VERSION));
        assert_eq!(m["claim_id"], json!(claim));
        assert_eq!(m["record_count"], json!(1_i64));
        assert_eq!(m["head_hash"], json!("h1"));
        assert!(m["bundle_hash"].is_string());
        assert!(m["pl_version"].is_string());
        assert!(m["source_id"].is_string());
        assert!(m["created_at"].is_string());
        assert_eq!(m["claim_status"]["implemented"], json!(false));
        assert_eq!(m["claim_status"]["deployed"], json!(false));
        assert_eq!(m["claim_status"]["proven"], json!(false));
        assert_eq!(m["claim_status"]["overall"], json!("unknown"));
        assert_eq!(m["records"], Value::Array(vec![Value::Object(rec(Some(claim), None, Some("h1")))]));
    }

    #[test]
    fn test_create_multiple_records() {
        let claim = "c2";
        let entries = vec![
            rec(None, None, Some("h0")),
            rec(Some(claim), None, Some("h1")),
            rec(None, None, Some("h2")),
        ];
        let res = create(&entries, claim);
        assert!(res.is_ok());
        let m = res.unwrap().as_object().expect("manifest object");
        assert_eq!(m["record_count"], json!(3_i64));
        assert_eq!(m["head_hash"], json!("h1"));
        assert_eq!(m["bundle_hash"].as_str().unwrap().len(), 64); // assuming hex hash length
        let records = m["records"].as_array().expect("records array");
        assert_eq!(records.len(), 3);
        assert_eq!(records[0], Value::Object(rec(None, None, Some("h0"))));
        assert_eq!(records[1], Value::Object(rec(Some(claim), None, Some("h1"))));
        assert_eq!(records[2], Value::Object(rec(None, None, Some("h2"))));
    }

    #[test]
    fn test_create_boundary_first_only() {
        let claim = "edge";
        let entries = vec![rec(Some(claim), None, Some("genesis_hash"))];
        let res = create(&entries, claim);
        assert!(res.is_ok());
        let m = res.unwrap().as_object().expect("manifest object");
        assert_eq!(m["record_count"], json!(1_i64));
        assert_eq!(m["head_hash"], json!("genesis_hash"));
    }

    #[test]
    fn test_create_unknown_claim_error() {
        let claim = "missing";
       
