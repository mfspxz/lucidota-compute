# Burn execution exec-06eb351852df

- ts: 2026-10-08T20:39:27Z
- lane: nvidia
- task_id: task-a2001343056b
- kind: testgen_rs (round 6)
- objective: generate 6 unit tests for semantics in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 482c097ce1572f08
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 77489
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-06eb351852df"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-06eb351852df.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_semantics {
    use super::*;
    use std::collections::HashMap;
    use serde_json::{json, Value};

    /// Helper to build an entry map.
    fn make_entry(
        actor: &str,
        kind: &str,
        state: Option<&str>,
        claim_id: Option<&str>,
        result: Option<&str>,
    ) -> HashMap<String, Value> {
        let mut m = HashMap::new();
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
    fn happy_path_simple_assertion_then_verification() {
        let mut rep = Report::new();
        let entries = vec![
            make_entry("alice", "assertion", Some("depth"), Some("c1"), None),
            make_entry("bob", "verification", Some("depth"), Some("c1"), Some("pass")),
        ];
        semantics(&entries, &mut rep);
        assert_eq!(rep.checked, 2);
        assert!(rep.failures.is_empty());
    }

    #[test]
    fn happy_path_multiple_dimensions() {
        let mut rep = Report::new();
        let entries = vec![
            make_entry("alice", "assertion", Some("depth"), Some("c1"), None),
            make_entry("bob", "assertion", Some("temp"), Some("c2"), None),
            make_entry("carol", "verification", Some("depth"), Some("c1"), Some("fail")),
            make_entry("dave", "verification", Some("temp"), Some("c2"), Some("error")),
        ];
        semantics(&entries, &mut rep);
        assert_eq!(rep.checked, 4);
        assert!(rep.failures.is_empty());
    }

    #[test]
    fn happy_path_boundary_empty_entries() {
        let mut rep = Report::new();
        let entries: Vec<HashMap<String, Value>> = vec![];
        semantics(&entries, &mut rep);
        assert_eq!(rep.checked, 0);
        assert!(rep.failures.is_empty());
    }

    #[test]
    fn error_path_invalid_dimension() {
        let mut rep = Report::new();
        let entries = vec![make_entry(
            "alice",
            "assertion",
            Some("unknown_dim"),
            Some("c1"),
            None,
        )];
        semantics(&entries, &mut rep);
        assert_eq!(rep.checked, 0);
        assert!(!rep.failures.is_empty());
        assert!(rep.failures[0].contains("invalid dimension"));
    }

    #[test]
    fn error_path_verification_without_assertion() {
        let mut rep = Report::new();
        let entries = vec![make_entry(
            "alice",
            "verification",
            Some("depth"),
            Some("c1"),
            Some("pass"),
        )];
        semantics(&entries, &mut rep);
        assert_eq!(rep.checked, 0);
        assert!(!rep.failures.is_empty());
        assert!(rep.failures[0].contains("ve
