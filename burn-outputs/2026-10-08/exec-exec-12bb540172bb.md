# Burn execution exec-12bb540172bb

- ts: 2026-10-08T20:55:34Z
- lane: nvidia
- task_id: task-1afae12825e0
- kind: testgen_rs (round 11)
- objective: generate 6 unit tests for read_gates in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 6d6a8950ba02b47a
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18887
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-12bb540172bb"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-12bb540172bb.txt

## Output excerpt

#[cfg(test)]
mod tests_read_gates {
    use super::*;
    use serde_json::{Map, Value};
    use crate::audit::{Report};

    fn make_report() -> Report {
        Report::default()
    }

    #[test]
    fn happy_path_all_ok() {
        let entries: Vec<Map<String, Value>> = vec![];
        let mut rep = make_report();
        read_gates(&entries, &mut rep);
        assert!(rep.ok());
    }

    #[test]
    fn boundary_single_valid_claim() {
        let mut m = Map::new();
        m.insert("kind".into(), json!("claim"));
        m.insert("id".into(), json!("boundary"));
        m.insert("text".into(), json!("ok"));
        let entries = &[m];
        let mut rep = make_report();
        read_gates(entries, &mut rep);
        assert!(rep.ok());
    }

    #[test]
    fn integrity_failure_missing_id() {
        let mut m = Map::new();
        m.insert("kind".into(), json!("claim"));
        m.insert("text".into(), json!("no-id"));
        let entries = &[m];
        let mut rep = make_report();
        read_gates(entries, &mut rep);
        assert!(!rep.ok());
    }

    #[test]
    fn semantics_failure_bad_state() {
        let mut m = Map::new();
        m.insert("kind".into(), json!("claim"));
        m.insert("id".into(), json!("sem"));
        m.insert("text".into(), json!("x"));
        m.insert("state".into(), json!("not_a_dim")); // assuming semantics checks state
        let entries = &[m];
        let mut rep = make_report();
        read_gates(entries, &mut rep);
        assert!(!rep.ok());
    }

    #[test]
    fn freshness_failure_old_timestamp() {
        let mut m = Map::new();
        m.insert("kind".into(), json!("claim"));
        m.insert("id".into(), json!("fresh"));
        m.insert("text".into(), json!("old"));
        m.insert("timestamp".into(), json!(0_i64)); // ancient timestamp
        let entries = &[m];
        let mut rep = make_report();
        read_gates(entries, &mut rep);
        assert!(!rep.ok());
    }

    #[test]
    fn adversarial_non_string_kind() {
        let mut m = Map::new();
        m.insert("kind".into(), json!(42)); // number instead of string
        m.insert("id".into(), json!("adv"));
        m.insert("text".into(), json!("weird"));
        let entries = &[m];
        let mut rep = make_report();
        // Should not panic; just observe the outcome
        read_gates(entries, &mut rep);
        // Expect not ok due to malformed data
        assert!(!rep.ok());
    }
}
