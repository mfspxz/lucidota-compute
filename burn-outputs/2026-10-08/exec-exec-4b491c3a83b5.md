# Burn execution exec-4b491c3a83b5

- ts: 2026-10-08T20:52:22Z
- lane: nvidia
- task_id: task-e8cfd2915417
- kind: testgen_rs (round 10)
- objective: generate 6 unit tests for read_gates in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 8c31f9e3bb189ef7
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21893
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-4b491c3a83b5"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-4b491c3a83b5.txt

## Output excerpt

#[cfg(test)]
mod tests_read_gates {
    use super::*;
    use serde_json::{Map, Value};

    fn empty_report() -> audit::Report {
        audit::Report::default()
    }

    #[test]
    fn test_read_gates_all_pass() {
        let mut rep = empty_report();
        let entries: Vec<Map<String, Value>> = vec![];
        read_gates(&entries, &mut rep);
        assert!(rep.ok());
    }

    #[test]
    fn test_read_gates_integrity_fails() {
        let mut rep = empty_report();
        let mut m = Map::new();
        m.insert("id".into(), Value::String("x".into()));
        let entries = vec![m];
        read_gates(&entries, &mut rep);
        assert!(!rep.ok());
    }

    #[test]
    fn test_read_gates_semantics_fails() {
        let mut rep = empty_report();
        let mut m = Map::new();
        m.insert("kind".into(), Value::String("claim".into()));
        m.insert("id".into(), Value::String("1".into()));
        // missing "text" which semantics likely requires
        let entries = vec![m];
        read_gates(&entries, &mut rep);
        assert!(!rep.ok());
    }

    #[test]
    fn test_read_gates_freshness_fails() {
        let mut rep = empty_report();
        let mut m = Map::new();
        m.insert("kind".into(), Value::String("claim".into()));
        m.insert("id".into(), Value::String("1".into()));
        m.insert("text".into(), Value::String("hello".into()));
        m.insert("timestamp".into(), Value::Number(serde_json::Number::from(0))); // too old
        let entries = vec![m];
        read_gates(&entries, &mut rep);
        assert!(!rep.ok());
    }

    #[test]
    fn test_read_gates_adversarial_malformed_input() {
        let mut rep = empty_report();
        let mut m = Map::new();
        m.insert("weird".into(),
                 Value::Array(vec![Value::Bool(true), Value::Null, Value::Object(Map::new())]));
        let entries = vec![m];
        // Should not panic; integrity likely fails
        read_gates(&entries, &mut rep);
        assert!(!rep.ok());
    }

    #[test]
    fn test_read_gates_does_not_mutate_entries() {
        let mut rep = empty_report();
        let mut m = Map::new();
        m.insert("kind".into(), Value::String("claim".into()));
        m.insert("id".into(), Value::String("1".into()));
        m.insert("text".into(), Value::String("hi".into()));
        let mut entries = vec![m];
        let entries_clone = entries.clone();
        read_gates(&entries, &mut rep);
        assert_eq!(entries, entries_clone);
    }
}
