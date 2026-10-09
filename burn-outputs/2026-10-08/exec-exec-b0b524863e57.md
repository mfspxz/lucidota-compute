# Burn execution exec-b0b524863e57

- ts: 2026-10-08T20:19:14Z
- lane: nvidia
- task_id: task-ae0ab535cc7b
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for create in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: badefd236f14a11d
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21256
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-b0b524863e57"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-b0b524863e57.txt

## Output excerpt

#[cfg(test)]
mod tests_create {
    use super::*;
    use serde_json::{json, Map, Value};

    fn make_entry(id: Option<&str>, claim_id: Option<&str>, hash: Option<&str>) -> Map<String, Value> {
        let mut m = Map::new();
        if let Some(id) = id { m.insert("id".into(), json!(id)); }
        if let Some(claim_id) = claim_id { m.insert("claim_id".into(), json!(claim_id)); }
        if let Some(hash) = hash { m.insert("hash".into(), json!(hash)); }
        m
    }

    #[test]
    fn test_create_simple_success() {
        let claim = "c1";
        let mut e = Map::new();
        e.insert("id".into(), json!(claim));
        e.insert("hash".into(), json!("h1"));
        let entries = vec![e];
        let res = create(&entries, claim);
        assert!(res.is_ok());
        let bundle = res.unwrap();
        assert_eq!(bundle["record_count"], json!(1));
        assert_eq!(bundle["claim_id"], json!(claim));
        assert_eq!(bundle["head_hash"], json!("h1"));
        let expected_bh = bundle_hash(&[Value::Object(e.clone())]).unwrap();
        assert_eq!(bundle["bundle_hash"], json!(expected_bh));
    }

    #[test]
    fn test_create_last_record_boundary() {
        let claim = "c2";
        let e1 = make_entry(Some("other"), None, Some("h0"));
        let e2 = make_entry(Some(claim), None, Some("h1"));
        let e3 = make_entry(Some(claim), None, Some("h2")); // last occurrence
        let entries = vec![e1, e2, e3];
        let res = create(&entries, claim);
        assert!(res.is_ok());
        let bundle = res.unwrap();
        assert_eq!(bundle["record_count"], json!(3));
        assert_eq!(bundle["head_hash"], json!("h2"));
        let expected_bh = bundle_hash(&[
            Value::Object(e1.clone()),
            Value::Object(e2.clone()),
            Value::Object(e3.clone()),
        ]).unwrap();
        assert_eq!(bundle["bundle_hash"], json!(expected_bh));
    }

    #[test]
    fn test_create_via_claim_id_field() {
        let claim = "c3";
        let e = make_entry(None, Some(claim), Some("hx"));
        let entries = vec![e];
        let res = create(&entries, claim);
        assert!(res.is_ok());
        let bundle = res.unwrap();
        assert_eq!(bundle["record_count"], json!(1));
        assert_eq!(bundle["claim_id"], json!(claim));
        assert_eq!(bundle["head_hash"], json!("hx"));
    }

    #[test]
    fn test_create_unknown_claim() {
        let claim = "missing";
        let e = make_entry(Some("other"), None, Some("h0"));
        let entries = vec![e];
        let err = create(&entries, claim).unwrap_err();
        assert!(err.contains("unknown claim"));
    }

    #[test]
    fn test_create_semantic_error() {
        // Provide two entries with conflicting claim IDs to trigger model::fold error
        let claim = "c4";
        let e1 = make_entry(Some(claim), None, Some("h1"));
        let e2 = make_entry(Some("different"), None, Some("h2"));
        let entries = vec![e1, e2];
        let err = create(&entries
