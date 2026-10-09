# Burn execution exec-923edc779fa4

- ts: 2026-10-08T20:19:59Z
- lane: nvidia
- task_id: task-c50586e86a3e
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for read_gates in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 2f792751d5876eab
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 17333
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-923edc779fa4"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-923edc779fa4.txt

## Output excerpt

#[cfg(test)]
mod tests_read_gates {
    use super::*;
    use serde_json::{Map, Value};

    fn empty_report() -> audit::Report {
        audit::Report::default()
    }

    #[test]
    fn happy_path_empty_entries() {
        let entries: Vec<Map<String, Value>> = Vec::new();
        let mut rep = empty_report();
        read_gates(&entries, &mut rep);
        assert!(rep.ok());
    }

    #[test]
    fn happy_path_valid_claim() {
        let mut m = Map::new();
        m.insert("kind".into(), Value::String("claim".into()));
        m.insert("id".into(), Value::String("abc123".into()));
        m.insert("subject".into(), Value::String("math".into()));
        m.insert("text".into(), Value::String("prove".into()));
        let entries = vec![m];
        let mut rep = empty_report();
        read_gates(&entries, &mut rep);
        assert!(rep.ok());
    }

    #[test]
    fn boundary_many_entries() {
        let mut entries = Vec::with_capacity(1000);
        for i in 0..1000 {
            let mut m = Map::new();
            m.insert("kind".into(), Value::String("claim".into()));
            m.insert("id".into(), Value::String(format!("id{}", i)));
            m.insert("subject".into(), Value::String("sub".into()));
            m.insert("text".into(), Value::String("txt".into()));
            entries.push(m);
        }
        let mut rep = empty_report();
        read_gates(&entries, &mut rep);
        assert!(rep.ok());
    }

    #[test]
    fn error_path_integrity_failure() {
        // missing "kind" field -> integrity should fail
        let mut m = Map::new();
        m.insert("id".into(), Value::String("x".into()));
        let entries = vec![m];
        let mut rep = empty_report();
        read_gates(&entries, &mut rep);
        assert!(!rep.ok());
    }

    #[test]
    fn error_path_semantics_failure() {
        // has kind but missing id for claim -> semantics fails
        let mut m = Map::new();
        m.insert("kind".into(), Value::String("claim".into()));
        m.insert("subject".into(), Value::String("s".into()));
        m.insert("text".into(), Value::String("t".into()));
        let entries = vec![m];
        let mut rep = empty_report();
        read_gates(&entries, &mut rep);
        assert!(!rep.ok());
    }

    #[test]
    fn adversarial_malformed_values() {
        // deeply nested array to cause stress
        let mut deep = Value::Null;
        for _ in 0..1000 {
            deep = Value::Array(vec![deep]);
        }
        let mut m = Map::new();
        m.insert("kind".into(), Value::String("claim".into()));
        m.insert("id".into(), Value::String("bad".into()));
        m.insert("subject".into(), deep.clone());
        m.insert("text".into(), deep);
        let entries = vec![m];
        let mut rep = empty_report();
        read_gates(&entries, &mut rep);
        // expecting that the function does not panic and report is not ok
        assert!(!rep.ok());
    }
}
