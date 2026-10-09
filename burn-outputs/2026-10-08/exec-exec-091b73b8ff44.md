# Burn execution exec-091b73b8ff44

- ts: 2026-10-08T20:26:30Z
- lane: nvidia
- task_id: task-42ef0a603067
- kind: testgen_rs (round 2)
- objective: generate 6 unit tests for read_gates in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: acb71818e91bb7fc
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21259
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-091b73b8ff44"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-091b73b8ff44.txt

## Output excerpt

#[cfg(test)]
mod tests_read_gates {
    use super::*;
    use crate::audit::Report;
    use serde_json::{Map, Value};

    fn make_entry(kind: &str, id: &str, text: Option<&str>) -> Map<String, Value> {
        let mut m = Map::new();
        m.insert("kind".into(), json!(kind));
        m.insert("id".into(), json!(id));
        if let Some(t) = text {
            m.insert("text".into(), json!(t));
        }
        m
    }

    #[test]
    fn happy_path_all_pass() {
        let entries = vec![
            make_entry("claim", "c1", Some("ok")),
            make_entry("claim", "c2", Some("other")),
        ];
        let mut rep = Report::default();
        read_gates(&entries, &mut rep);
        // check: integrity, semantics, freshness all succeed
        assert!(rep.ok(), "expected all gates to pass");
    }

    #[test]
    fn boundary_empty_entries() {
        let entries: Vec<Map<String, Value>> = vec![];
        let mut rep = Report::default();
        read_gates(&entries, &mut rep);
        // check: empty input should not trigger any gate failure
        assert!(rep.ok(), "expected empty entries to pass");
    }

    #[test]
    fn boundary_single_entry_missing_text() {
        let entries = vec![make_entry("claim", "lonely", None)];
        let mut rep = Report::default();
        read_gates(&entries, &mut rep);
        // check: missing optional text field should not cause failure
        assert!(rep.ok(), "expected entry without text to pass");
    }

    #[test]
    fn error_path_integrity_fails() {
        // duplicate claim id with different text -> integrity violation
        let mut m1 = Map::new();
        m1.insert("kind".into(), json!("claim"));
        m1.insert("id".into(), json!("dup"));
        m1.insert("text".into(), json!("first"));
        let mut m2 = m1.clone();
        m2.insert("text".into(), json!("second"));
        let entries = vec![m1, m2];
        let mut rep = Report::default();
        read_gates(&entries, &mut rep);
        // check: integrity gate must detect the conflict
        assert!(!rep.ok(), "expected integrity failure on duplicate id with different text");
    }

    #[test]
    fn error_path_semantics_fails() {
        // unknown kind -> semantics violation
        let entries = vec![make_entry("unknown_kind", "x1", Some("txt"))];
        let mut rep = Report::default();
        read_gates(&entries, &mut rep);
        // check: semantics gate must reject unknown kind
        assert!(!rep.ok(), "expected semantics failure on unknown kind");
    }

    #[test]
    fn adversarial_malformed_input() {
        // non‑string id (hostile caller supplies wrong type)
        let mut m = Map::new();
        m.insert("kind".into(), json!("claim"));
        m.insert("id".into(), json!(42)); // invalid type
        m.insert("text".into(), json!("txt"));
        let entries = vec![m];
        let mut rep = Report::default();
        read_gates(&entries, &mut rep);
        // check: any gate should treat malforme
