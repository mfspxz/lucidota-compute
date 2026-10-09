# Burn execution exec-5eb9bc5f98ae

- ts: 2026-10-08T21:02:18Z
- lane: nvidia
- task_id: task-caef7958c06f
- kind: testgen_rs (round 13)
- objective: generate 6 unit tests for read_gates in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 71c09a650c82dfe5
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 28944
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-5eb9bc5f98ae"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-5eb9bc5f98ae.txt

## Output excerpt

#[cfg(test)]
mod tests_read_gates {
    use super::*;
    use serde_json::{Value, Map};
    use crate::audit;

    #[test]
    fn test_read_gates_empty_entries() {
        let entries: Vec<Map<String, Value>> = Vec::new();
        let mut rep = audit::Report::default();
        read_gates(&entries, &mut rep);
        assert!(rep.ok());
    }

    #[test]
    fn test_read_gates_valid_single_claim() {
        let mut m = Map::new();
        m.insert("kind".into(), Value::String("claim".into()));
        m.insert("id".into(), Value::String("test1".into()));
        m.insert("subject".into(), Value::String("subj".into()));
        m.insert("text".into(), Value::String("txt".into()));
        let entries = vec![m];
        let mut rep = audit::Report::default();
        read_gates(&entries, &mut rep);
        assert!(rep.ok());
    }

    #[test]
    fn test_read_gates_many_valid_entries() {
        let mut entries = Vec::new();
        for i in 0..100 {
            let mut m = Map::new();
            m.insert("kind".into(), Value::String("claim".into()));
            m.insert("id".into(), Value::String(format!("id{}", i)));
            m.insert("subject".into(), Value::String("subj".into()));
            m.insert("text".into(), Value::String("txt".into()));
            entries.push(m);
        }
        let mut rep = audit::Report::default();
        read_gates(&entries, &mut rep);
        assert!(rep.ok());
    }

    #[test]
    fn test_read_gates_integrity_failure_duplicate_id_different_text() {
        let mut m1 = Map::new();
        m1.insert("kind".into(), Value::String("claim".into()));
        m1.insert("id".into(), Value::String("dup".into()));
        m1.insert("subject".into(), Value::String("subj1".into()));
        m1.insert("text".into(), Value::String("text1".into()));
        let mut m2 = Map::new();
        m2.insert("kind".into(), Value::String("claim".into()));
        m2.insert("id".into(), Value::String("dup".into()));
        m2.insert("subject".into(), Value::String("subj2".into()));
        m2.insert("text".into(), Value::String("text2".into()));
        let entries = vec![m1, m2];
        let mut rep = audit::Report::default();
        read_gates(&entries, &mut rep);
        assert!(!rep.ok(), "integrity should fail on duplicate id with different text");
    }

    #[test]
    fn test_read_gates_semantics_failure_missing_subject() {
        let mut m = Map::new();
        m.insert("kind".into
