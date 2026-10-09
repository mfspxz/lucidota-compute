# Burn execution exec-75c050a312c2

- ts: 2026-10-08T20:38:40Z
- lane: nvidia
- task_id: task-fbaa9d19be2d
- kind: testgen_rs (round 6)
- objective: generate 6 unit tests for verify_bundle in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: e2c6bf1a7c215c44
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 23186
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-75c050a312c2"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-75c050a312c2.txt

## Output excerpt

#[cfg(test)]
mod tests_verify_bundle {
    use super::*;
    use serde_json::{json, Value, Map};

    fn empty_record() -> Map<String, Value> {
        let mut m = Map::new();
        m.insert("schema".to_string(), json!(1));
        // Minimal fields expected by ledger::verify_chain and model::fold
        m.insert("prev".to_string(), json!(Value::Null));
        m.insert("data".to_string(), json!(Value::Array(vec![])));
        m
    }

    #[test]
    fn test_happy_path_single_record() {
        let mut entries = Vec::new();
        let rec = empty_record();
        entries.push(rec.clone());
        let records: Vec<Value> = entries.iter().cloned().map(Value::Object).collect();
        let bundle_hash = super::bundle_hash(&records).expect("hash computation");
        let claims = super::model::fold(&entries).expect("fold");
        let claim_id = "single".to_string();
        let claim = claims.get(&claim_id).expect("claim present");
        let overall = claim.overall().to_lowercase().replace(' ', "_");
        let claim_status = json!({
            "implemented": claim.dims.get("implemented").and_then(|v| v.as_str()).map(|s| s.to_lowercase()).unwrap_or_default(),
            "deployed": claim.dims.get("deployed").and_then(|v| v.as_str()).map(|s| s.to_lowercase()).unwrap_or_default(),
            "proven": claim.dims.get("proven").and_then(|v| v.as_str()).map(|s| s.to_lowercase()).unwrap_or_default(),
            "overall": overall,
        });
        let mut bundle = Map::new();
        bundle.insert("bundle".to_string(), json!(super::BUNDLE_VERSION));
        bundle.insert("claim_id".to_string(), json!(claim_id));
        bundle.insert("records".to_string(), json!(records));
        bundle.insert("bundle_hash".to_string(), json!(bundle_hash));
        bundle.insert("claim_status".to_string(), claim_status);
        let value = Value::Object(bundle);
        let verdict = super::verify_bundle(&value).expect("valid bundle");
        assert_eq!(verdict.claim_id, claim_id);
        assert_eq!(verdict.record_count, 1);
        assert_eq!(verdict.overall, overall);
    }

    #[test]
    fn test_happy_path_multiple_records() {
        let mut entries = Vec::
