# Burn execution exec-6a3f169eb202

- ts: 2026-10-08T20:45:51Z
- lane: nvidia
- task_id: task-a4356ac0a84c
- kind: testgen_rs (round 8)
- objective: generate 6 unit tests for read_gates in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: f180770ee1d037b4
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18701
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-6a3f169eb202"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-6a3f169eb202.txt

## Output excerpt

#[cfg(test)]
mod tests_read_gates {
    use super::*;
    use serde_json::{Map, Value};

    fn empty_report() -> audit::Report {
        audit::Report::default()
    }

    #[test]
    fn happy_path_all_checks_pass() {
        let mut rep = empty_report();
        let mut m = Map::new();
        m.insert("kind".into(), Value::String("claim".into()));
        m.insert("id".into(), Value::String("test1".into()));
        m.insert("text".into(), Value::String("hello".into()));
        m.insert("subject".into(), Value::String("subj".into()));
        let entries = vec![m];
        read_gates(&entries, &mut rep);
        assert!(rep.ok());
    }

    #[test]
    fn boundary_empty_entries() {
        let mut rep = empty_report();
        let entries: Vec<Map<String, Value>> = vec![];
        read_gates(&entries, &mut rep);
        assert!(rep.ok());
    }

    #[test]
    fn boundary_missing_kind() {
        let mut rep = empty_report();
        let mut m = Map::new();
        m.insert("id".into(), Value::String("x".into()));
        m.insert("text".into(), Value::String("t".into()));
        let entries = vec![m];
        read_gates(&entries, &mut rep);
        assert!(!rep.ok());
    }

    #[test]
    fn error_path_integrity_fails_duplicate_id_different_kind() {
        let mut rep = empty_report();
        let mut m1 = Map::new();
        m1.insert("kind".into(), Value::String("claim".into()));
        m1.insert("id".into(), Value::String("dup".into()));
        m1.insert("text".into(), Value::String("a".into()));
        let mut m2 = Map::new();
        m2.insert("kind".into(), Value::String("assert".into()));
        m2.insert("id".into(), Value::String("dup".into()));
        m2.insert("state".into(), Value::String("ok".into()));
        m2.insert("evidence".into(), Value::String("e".into()));
        let entries = vec![m1, m2];
        read_gates(&entries, &mut rep);
        assert!(!rep.ok());
    }

    #[test]
    fn error_path_semantics_fails_missing_required_field() {
        let mut rep = empty_report();
        let mut m = Map::new();
        m.insert("kind".into(), Value::String("claim".into()));
        m.insert("id".into(), Value::String("s1".into()));
        // missing text
        let entries = vec![m];
        read_gates(&entries, &mut rep);
        assert!(!rep.ok());
    }

    #[test]
    fn adversarial_malformed_types_and_extra_nesting() {
        let mut rep = empty_report();
        let mut m = Map::new();
        m.insert("kind".into(), Value::String("claim".into()));
        m.insert("id".into(), Value::String("bad".into()));
        m.insert("text".into(), Value::Array(vec![Value::String("oops".into())])); // wrong type
        m.insert("extra".into(), Value::Object(Map::new()));
        let entries = vec![m];
        // Should not panic; integrity likely fails
        read_gates(&entries, &mut rep);
        assert!(!rep.ok());
    }
}
