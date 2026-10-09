# Burn execution exec-f72130d0fc35

- ts: 2026-10-08T20:19:14Z
- lane: nvidia
- task_id: task-01a28735dca8
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for semantics in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 0d18caf541ea9666
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 27050
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-f72130d0fc35"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-f72130d0fc35.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_semantics {
    use super::*;
    use serde_json::{Map, Value};

    fn entry(
        actor: &str,
        kind: &str,
        state: Option<&str>,
        claim_id: Option<&str>,
        result: Option<&str>,
    ) -> Map<String, Value> {
        let mut m = Map::new();
        m.insert("actor".to_string(), Value::String(actor.to_string()));
        m.insert("kind".to_string(), Value::String(kind.to_string()));
        if let Some(s) = state {
            m.insert("state".to_string(), Value::String(s.to_string()));
        }
        if let Some(c) = claim_id {
            m.insert("claim_id".to_string(), Value::String(c.to_string()));
        }
        if let Some(r) = result {
            m.insert("result".to_string(), Value::String(r.to_string()));
        }
        m
    }

    #[test]
    fn happy_path_assertion_then_verification() {
        let mut rep = Report { checked: 0, failures: Vec::new() };
        let entries = vec![
            entry("alice", "assertion", Some("ready"), Some("c1"), None),
            entry("bob", "verification", Some("ready"), Some("c1"), Some("pass")),
        ];
        semantics(&entries, &mut rep);
        assert_eq!(rep.checked, 2);
        assert!(rep.failures.is_empty());
    }

    #[test]
    fn happy_path_multiple_dims_and_interleaved() {
        let mut rep = Report { checked: 0, failures: Vec::new() };
        let entries = vec![
            entry("a", "assertion", Some("ready"), Some("c1"), None),
            entry("a", "assertion", Some("processed"), Some("c1"), None),
            entry("b", "verification", Some("ready"), Some("c1"), Some("fail")),
            entry("c", "verification", Some("processed"), Some("c1"), Some("pass")),
        ];
        semantics(&entries, &mut rep);
        assert_eq!(rep.checked, 4);
        assert!(rep.failures.is_empty());
    }

    #[test]
    fn happy_path_empty_entries() {
        let mut rep = Report { checked: 0, failures: Vec::new() };
        let entries: Vec<Map<String, Value>> = vec![];
        semantics(&entries, &mut rep);
        assert_eq!(rep.checked, 0);
        assert!(rep.failures.is_empty());
    }

    #[test]
    fn error_path_verification_without_assertion() {
        let mut rep = Report { checked: 0, failures: Vec::new() };
        let entries = vec![
            entry("x", "verification", Some("ready"), Some("c1"), Some("pass")),
        ];
        semantics(&entries, &mut rep);
        assert_eq!(rep.checked, 0);
        assert!(!rep.failures.is_empty());
        assert!(rep.failures[0].contains("verification without prior assertion"));
    }

    #[test]
    fn error_path_invalid_dimension() {
        let mut rep = Report { checked: 0, failures: Vec::new() };
        let entries = vec![
            entry("x", "assertion", Some("unknown_dim"), Some("c1"), None),
        ];
        semantics(&entries, &mut rep);
        assert_eq!(rep.checked, 0);
        assert!(!rep.failures.is_empty());
        assert!(rep.
