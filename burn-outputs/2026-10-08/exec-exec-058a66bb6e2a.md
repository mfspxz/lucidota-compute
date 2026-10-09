# Burn execution exec-058a66bb6e2a

- ts: 2026-10-08T20:59:24Z
- lane: nvidia
- task_id: task-8974a2d08d1d
- kind: testgen_rs (round 12)
- objective: generate 6 unit tests for read_gates in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 79c4f5a182c867b9
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 51738
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-058a66bb6e2a"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-058a66bb6e2a.txt

## Output excerpt

#[cfg(test)]
mod tests_read_gates {
    use super::*;
    use crate::audit::Report;
    use serde_json::{Map, Value};

    fn make_entry(kind: &str, id: &str, text: &str) -> Map<String, Value> {
        let mut m = Map::new();
        m.insert("kind".into(), Value::String(kind.into()));
        m.insert("id".into(), Value::String(id.into()));
        m.insert("text".into(), Value::String(text.into()));
        m
    }

    #[test]
    fn happy_path_all_pass() {
        let entries = vec![
            make_entry("claim", "c1", "hello"),
            make_entry("claim", "c2", "world"),
        ];
        let mut rep = Report::default();
        read_gates(&entries, &mut rep);
        assert!(rep.ok());
    }

    #[test]
    fn boundary_empty_entries() {
        let entries: Vec<Map<String, Value>> = Vec::new();
        let mut rep = Report::default();
        read_gates(&entries, &mut rep);
        assert!(rep.ok());
    }

    #[test]
    fn boundary_single_entry_unknown_kind() {
        let mut m = Map::new();
        m.insert("kind".into(), Value::String("unknown".into()));
        m.insert("id".into(), Value::String("x".into()));
        m.insert("text".into(), Value::String("t".into()));
        let entries = vec![m];
        let mut rep = Report::default();
        read_gates(&entries, &mut rep);
        assert!(!rep.ok());
    }

    #[test]
    fn error_path_integrity_failure() {
        let mut e1 = Map::new();
        e1.insert("kind".into(), Value::String("claim".into()));
        e1.insert("id".into(), Value::String("dup".into()));
        e1.insert("text".into(), Value::String("a".into()));
        let mut e2 = e1.clone();
        e2.insert("text".into(), Value::String("b".into()));
        let entries = vec![e1, e2];
        let mut rep = Report::default();
        read_gates(&entries, &mut rep);
        assert!(!rep.ok());
    }

    #[test]
    fn error_path_semantics_failure() {
        let mut m = Map::new();
        m.insert("kind".into(), Value::String("claim".into()));
        m.insert("id".into(), Value::String("s1".into()));
        m.insert("text".into(), Value::String("t".into()));
        // missing "subject" field expected by semantics
        let entries = vec![m];
        let mut rep = Report::default();
        read_gates(&entries, &mut rep);
        assert!(!rep.ok());
    }

    #[test]
   
