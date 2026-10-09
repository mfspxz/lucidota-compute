# Burn execution exec-e8492c13ae77

- ts: 2026-10-08T20:23:16Z
- lane: nvidia
- task_id: task-0970e1fb0067
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for read_gates in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 5992b0367058eb8b
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 20821
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-e8492c13ae77"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-e8492c13ae77.txt

## Output excerpt

#[cfg(test)]
mod tests_read_gates {
    use super::*;
    use std::collections::HashMap;
    use serde_json::{Value, json};
    use crate::audit::Report;

    type Map = HashMap<String, Value>;

    fn new_report() -> Report {
        Report::new()
    }

    #[test]
    fn test_read_gates_empty() {
        let entries: Vec<Map> = Vec::new();
        let mut rep = new_report();
        read_gates(&entries, &mut rep);
        assert!(rep.ok());
    }

    #[test]
    fn test_read_gates_valid_single_claim() {
        let mut m = Map::new();
        m.insert("kind".into(), json!("claim"));
        m.insert("id".into(), json!("test1"));
        m.insert("subject".into(), json!("subj"));
        m.insert("text".into(), json!("txt"));
        let entries = vec![m];
        let mut rep = new_report();
        read_gates(&entries, &mut rep);
        assert!(rep.ok());
    }

    #[test]
    fn test_read_gates_multiple_valid() {
        let mut entries = Vec::new();
        for i in 0..3 {
            let mut m = Map::new();
            m.insert("kind".into(), json!("claim"));
            m.insert("id".into(), json!(format!("id{}", i)));
            m.insert("subject".into(), json!("subj"));
            m.insert("text".into(), json!("txt"));
            entries.push(m);
        }
        let mut rep = new_report();
        read_gates(&entries, &mut rep);
        assert!(rep.ok());
    }

    #[test]
    fn test_read_gates_integrity_failure() {
        // missing required "kind"
        let mut m = Map::new();
        m.insert("id".into(), json!("x"));
        let entries = vec![m];
        let mut rep = new_report();
        read_gates(&entries, &mut rep);
        assert!(!rep.ok());
    }

    #[test]
    fn test_read_gates_semantics_failure() {
        // kind present but empty id (likely invalid per semantics)
        let mut m = Map::new();
        m.insert("kind".into(), json!("claim"));
        m.insert("id".into(), json!(""));
        m.insert("subject".into(), json!("subj"));
        m.insert("text".into(), json!("txt"));
        let entries = vec![m];
        let mut rep = new_report();
        read_gates(&entries, &mut rep);
        assert!(!rep.ok());
    }

    #[test]
    fn test_read_gates_adversarial_deep_nesting() {
        fn deep(n: usize) -> Value {
            if n == 0 {
                json!("leaf")
            } else {
                json!([deep(n - 1)])
            }
        }
        let mut m = Map::new();
        m.insert("kind".into(), json!("claim"));
        m.insert("id".into(), json!("deep"));
        m.insert("subject".into(), json!(deep(100)));
        m.insert("text".into(), json!("text"));
        let entries = vec![m];
        let mut rep = new_report();
        let res = std::panic::catch_unwind(|| read_gates(&entries, &mut rep));
        assert!(res.is_ok());
    }
}
