# Burn execution exec-d550e9c169a7

- ts: 2026-10-08T20:25:32Z
- lane: nvidia
- task_id: task-1f467e82c89b
- kind: testgen_rs (round 2)
- objective: generate 6 unit tests for fail in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 630fd8da77e8e0a5
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 26881
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-d550e9c169a7"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-d550e9c169a7.txt

## Output excerpt

#[cfg(test)]
mod tests_fail {
    use super::*;
    use serde_json::{Map, Value, json};

    fn make_report() -> Report {
        Report::new()
    }

    #[test]
    fn test_fail_records_message() {
        let mut rep = make_report();
        rep.fail("boom".to_string());
        assert_eq!(rep.failures, vec!["boom".to_string()]);
    }

    #[test]
    fn test_ok_when_no_failures() {
        let rep = make_report();
        assert!(rep.ok());
    }

    #[test]
    fn test_warn_does_not_affect_ok() {
        let mut rep = make_report();
        rep.warn("note".to_string());
        assert!(rep.ok());
        assert_eq!(rep.warnings, vec!["note".to_string()]);
    }

    #[test]
    fn integrity_detects_missing_field() {
        let mut entry: Map<String, Value> = Map::new();
        entry.insert("schema".to_string(), json!("schema"));
        entry.insert("prev_hash".to_string(), json!("0"));
        entry.insert("hash".to_string(), json!("1"));
        entry.insert("recorded_at".to_string(), json!(0));
        let entries = vec![entry];
        let mut rep = make_report();
        integrity(&entries, &mut rep);
        assert!(rep.failures.iter().any(|msg| msg.contains("missing kind")));
    }

    #[test]
    fn semantics_detects_empty_actor() {
        let mut entry: Map<String, Value> = Map::new();
        entry.insert("actor".to_string(), json!(""));
        entry.insert("kind".to_string(), json!("assertion"));
        entry.insert("state".to_string(), json!("some_dim"));
        entry.insert("claim_id".to_string(), json!("c1"));
        let entries = vec![entry];
        let mut rep = make_report();
        semantics(&entries, &mut rep);
        assert!(rep.failures.iter().any(|msg| msg.contains("empty actor")));
    }

    #[test]
    fn adversarial_huge_input_does_not_panic() {
        let huge = "x".repeat(10_000_000);
        let mut entry: Map<String, Value> = Map::new();
        entry.insert("actor".to_string(), json!(huge.clone()));
        entry.insert("kind".to_string(), json!("assertion"));
        entry.insert("state".to_string(), json!("some_dim"));
        entry.insert("claim_id".to_string(), json!(huge));
       
