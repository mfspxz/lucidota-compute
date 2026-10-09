# Burn execution exec-94123f7eeb9c

- ts: 2026-10-08T20:33:03Z
- lane: nvidia
- task_id: task-26eda084bc32
- kind: testgen_rs (round 4)
- objective: generate 6 unit tests for read_gates in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 195195d23af72e78
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 27520
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-94123f7eeb9c"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-94123f7eeb9c.txt

## Output excerpt

#[cfg(test)]
mod tests_read_gates {
    use super::*;
    use crate::audit::Report;
    use serde_json::{json, Value};
    use std::collections::HashMap;

    fn make_entry(kind: &str, id: &str, text: &str) -> HashMap<String, Value> {
        let mut m = HashMap::new();
        m.insert("kind".into(), json!(kind));
        m.insert("id".into(), json!(id));
        m.insert("text".into(), json!(text));
        m
    }

    #[test]
    fn test_read_gates_happy_path() {
        let entries = vec![make_entry("claim", "1", "ok")];
        let mut rep = Report::default();
        read_gates(&entries, &mut rep);
        assert!(rep.ok());
    }

    #[test]
    fn test_read_gates_empty_entries() {
        let entries: Vec<HashMap<String, Value>> = vec![];
        let mut rep = Report::default();
        read_gates(&entries, &mut rep);
        assert!(rep.ok());
    }

    #[test]
    fn test_read_gates_boundary_large() {
        let entries = (0..1000)
            .map(|i| make_entry("claim", &i.to_string(), "text"))
            .collect();
        let mut rep = Report::default();
        read_gates(&entries, &mut rep);
        assert!(rep.ok());
    }

    #[test]
    fn test_read_gates_integrity_failure() {
        let mut m = HashMap::new();
        m.insert("kind".into(), json!("claim"));
        m.insert("text".into(), json!("text")); // missing id
        let entries = vec![m];
        let mut rep = Report::default();
        read_gates(&entries, &mut rep);
        assert!(!rep.ok());
    }

    #[test]
    fn test_read_gates_semantics_failure() {
        let mut m = HashMap::new();
        m.insert("kind".into(), json!("claim"));
        m.insert("id".into(), json!("1"));
        m.insert("text".into(), json!("text")); // missing subject expected by semantics
        let entries = vec![m];
        let mut rep = Report::default();
        read_gates(&entries, &mut rep);
        assert!(!rep.ok());
    }

    #[test]
    fn test_read_gates_adversarial_malformed() {
        let mut m = HashMap::new();
        m.insert("kind".into(), json!(["array"])); // wrong type
        m.insert("id".into(), json!(123));        // wrong type
        m.insert("text".into(), json!(true));     // wrong type
        let entries = vec![m];
        let mut rep = Report::default();
        let result = std::panic::catch_unwind(|| read_gates(&entries, &mut rep));
        assert!(result.is_ok());
        assert!(!rep.ok());
    }
}
