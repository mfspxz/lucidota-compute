# Burn execution exec-7393c3ce7ea8

- ts: 2026-10-08T20:28:57Z
- lane: nvidia
- task_id: task-de0af3c618a8
- kind: testgen_rs (round 3)
- objective: generate 6 unit tests for create in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 4b643c59cb0d13ed
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 24283
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-7393c3ce7ea8"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-7393c3ce7ea8.txt

## Output excerpt

#[cfg(test)]
mod tests_create {
    use super::*;
    use serde_json::{json, Map, Value};

    fn make_entry(
        id: Option<&str>,
        claim_id: Option<&str>,
        hash: Option<&str>,
        implemented: bool,
        deployed: bool,
        proven: bool,
    ) -> Map<String, Value> {
        let mut m = Map::new();
        if let Some(v) = id {
            m.insert("id".to_string(), json!(v));
        }
        if let Some(v) = claim_id {
            m.insert("claim_id".to_string(), json!(v));
        }
        if let Some(v) = hash {
            m.insert("hash".to_string(), json!(v));
        }
        m.insert("implemented".to_string(), json!(implemented));
        m.insert("deployed".to_string(), json!(deployed));
        m.insert("proven".to_string(), json!(proven));
        m
    }

    #[test]
    fn test_create_simple() {
        let claim_id = "claim-a";
        let entry = make_entry(
            Some(claim_id),
            Some(claim_id),
            Some("hash1"),
            true,
            false,
            false,
        );
        let entries = vec![entry];
        let res = create(&entries, claim_id);
        assert!(res.is_ok());
        let bundle = res.unwrap();
        assert_eq!(
            bundle.get("claim_id").and_then(|v| v.as_str()),
            Some(claim_id)
        );
        assert_eq!(
            bundle.get("record_count").and_then(|v| v.as_i64()),
            Some(1)
        );
        assert_eq!(
            bundle.get("head_hash").and_then(|v| v.as_str()),
            Some("hash1")
        );
    }

    #[test]
    fn test_create_multiple_records_last_occurrence() {
        let claim_id = "claim-b";
        let e1 = make_entry(Some("other"), None, Some("h0"), false, false, false);
        let e2 = make_entry(
            Some(claim_id),
            Some(claim_id),
            Some("h1"),
            true,
            true,
            false,
        );
        let e3 = make_entry(
            Some("x"),
            Some(claim_id),
            Some("h2"),
            false,
            true,
            true,
        ); // last mention
        let entries = vec![e1, e2, e3];
        let res = create(&entries, claim_id);
        assert!(res.is_ok());
        let bundle = res.unwrap();
        assert_eq!(
            bundle.get("record_count").and_then(|v| v.as_i64()),
            Some(3)
        );
        assert_eq!(
            bundle.get("head_hash").and_then(|v| v.as_str()),
            Some("h2")
        );
    }

    #[test]
    fn test_create_claim_at_first_only() {
        let claim_id = "claim-c";
        let entry = make_entry(
            Some(claim_id),
            Some(claim_id),
            Some("genesis-hash"),
            false,
            false,
            true,
        );
        let entries = vec![entry];
        let res = create(&entries, claim_id);
        assert!(res.is_ok());
        let bundle = res.unwrap();
        assert_eq!(
            bundle.get("record_count").and
