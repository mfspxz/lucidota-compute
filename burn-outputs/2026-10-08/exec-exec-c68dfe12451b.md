# Burn execution exec-c68dfe12451b

- ts: 2026-10-08T21:11:05Z
- lane: nvidia
- task_id: task-42c6c8f9d483
- kind: testgen_rs (round 16)
- objective: generate 6 unit tests for semantics in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 52df08476a985ce1
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21442
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-c68dfe12451b"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-c68dfe12451b.txt

## Output excerpt

#[cfg(test)]
mod tests_semantics {
    use super::*;
    use std::collections::HashMap;
    use serde_json::Value;

    type Map = HashMap<String, Value>;

    struct Report {
        pub checked: usize,
        pub failures: Vec<String>,
    }

    impl Report {
        fn new() -> Self {
            Report {
                checked: 0,
                failures: Vec::new(),
            }
        }
        fn fail(&mut self, msg: &str) {
            self.failures.push(msg.to_string());
        }
    }

    fn make_entry(
        kind: &str,
        actor: &str,
        claim_id: Option<&str>,
        state: Option<&str>,
        result: Option<&str>,
    ) -> Map {
        let mut m = Map::new();
        m.insert("actor".to_string(), Value::String(actor.to_string()));
        m.insert("kind".to_string(), Value::String(kind.to_string()));
        if let Some(cid) = claim_id {
            m.insert("claim_id".to_string(), Value::String(cid.to_string()));
        }
        if let Some(st) = state {
            m.insert("state".to_string(), Value::String(st.to_string()));
        }
        if let Some(res) = result {
            m.insert("result".to_string(), Value::String(res.to_string()));
        }
        m
    }

    #[test]
    fn test_happy_assertion_then_verification() {
        let entries = vec![
            make_entry("assertion", "alice", Some("c1"), Some("active"), None),
            make_entry("verification", "bob", Some("c1"), Some("active"), Some("pass")),
        ];
        let mut rep = Report::new();
        semantics(&entries, &mut rep);
        assert_eq!(rep.checked, 2);
        assert!(rep.failures.is_empty());
    }

    #[test]
    fn test_happy_multiple_dimensions() {
        let entries = vec![
            make_entry("assertion", "alice", Some("c1"), Some("active"), None),
            make_entry("verification", "bob", Some("c1
