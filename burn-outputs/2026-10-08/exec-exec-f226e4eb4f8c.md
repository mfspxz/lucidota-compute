# Burn execution exec-f226e4eb4f8c

- ts: 2026-10-08T20:25:38Z
- lane: nvidia
- task_id: task-5733d27ce186
- kind: testgen_rs (round 2)
- objective: generate 6 unit tests for semantics in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 7fe14834c5e8d6df
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 24751
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-f226e4eb4f8c"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-f226e4eb4f8c.txt

## Output excerpt

#[cfg(test)]
mod tests_semantics {
    use super::*;
    use serde_json::{Value, json};
    use std::collections::HashMap;

    type Map = HashMap<String, Value>;

    fn make_entry(
        actor: &str,
        kind: &str,
        state: Option<&str>,
        claim_id: Option<&str>,
        result: Option<&str>,
    ) -> Map {
        let mut m = Map::new();
        m.insert("actor".to_string(), json!(actor));
        m.insert("kind".to_string(), json!(kind));
        if let Some(s) = state {
            m.insert("state".to_string(), json!(s));
        }
        if let Some(c) = claim_id {
            m.insert("claim_id".to_string(), json!(c));
        }
        if let Some(r) = result {
            m.insert("result".to_string(), json!(r));
        }
        m
    }

    #[test]
    fn semantics_assert_then_verify() {
        let entries = vec![
            make_entry("alice", "assertion", Some("temperature"), Some("c1"), None),
            make_entry("bob", "verification", Some("temperature"), Some("c1"), Some("pass")),
        ];
        let mut rep = Report {
            checked: 0,
            failures: Vec::new(),
        };
        semantics(&entries, &mut rep);
        assert_eq!(rep.checked, 2);
        assert!(rep.failures.is_empty());
    }

    #[test]
    fn semantics_multiple_assertions_latest_wins() {
        let entries = vec![
            make_entry("a1", "assertion", Some("temp"), Some("c1"), None),
            make_entry("a2", "assertion", Some("temp"), Some("c1"), None),
            make_entry("v1", "verification", Some("temp"), Some("c1"), Some("pass")),
        ];
        let mut rep = Report {
            checked: 0,
            failures: Vec::new(),
        };
        semantics(&entries, &mut rep);
        assert_eq!(rep.checked, 3);
        assert!(rep.failures.is_empty());
    }

    #[test]
    fn semantics_empty_input() {
        let entries: Vec<Map> = vec![];
        let mut rep = Report {
            checked: 0,
            failures: Vec::new(),
        };
        semantics(&entries, &mut rep);
        assert_eq!(rep.checked, 0);
        assert!(rep.failures.is_empty());
    }

    #[test]
    fn semantics_empty_actor_fails() {
        let entries = vec![make_entry("", "assertion", Some("temp"), Some("c1"), None)];
        let mut rep = Report {
            checked: 0,
            failures: Vec::new(),
        };
        semantics(&entries, &mut rep);
        assert!(rep.failures.iter().any(|msg| msg.contains("empty actor")));
    }

    #[test]
    fn semantics_invalid_dimension_fails() {
        let entries = vec![make_entry(
            "actor",
            "assertion",
            Some("not_a_dim"),
            Some("c1"),
            None,
        )];
        let mut rep = Report {
            checked: 0,
            failures: Vec::new(),
        };
        semantics(&entries, &mut rep);
        assert!(rep.failures.iter().any(|msg| msg.contains("invalid dimension")));
    }

    #[test]
    fn semantics_advers
