# Burn execution exec-fefcbb6db824

- ts: 2026-10-08T20:32:16Z
- lane: nvidia
- task_id: task-a5d0ec5d7c33
- kind: testgen_rs (round 4)
- objective: generate 6 unit tests for semantics in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 0647717c94168d08
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 35359
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-fefcbb6db824"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-fefcbb6db824.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_semantics {
    use super::*;
    use std::collections::HashMap;

    fn make_entry(
        actor: &'static str,
        kind: &'static str,
        state: Option<&'static str>,
        claim_id: Option<&'static str>,
        result: Option<&'static str>,
    ) -> HashMap<String, Value> {
        let mut m = HashMap::new();
        m.insert("actor".to_string(), Value::String(actor.to_string()));
        m.insert("kind".to_string(), Value::String(kind.to_string()));
        if let Some(s) = state {
            m.insert("state".to_string(), Value::String(s.to_string()));
        }
        if let Some(s) = claim_id {
            m.insert("claim_id".to_string(), Value::String(s.to_string()));
        }
        if let Some(s) = result {
            m.insert("result".to_string(), Value::String(s.to_string()));
        }
        m
    }

    #[test]
    fn happy_path_assert_then_verify() {
        let mut rep = Report::default();
        let entries = vec![
            make_entry("alice", "assertion", Some("dim1"), Some("c1"), None),
            make_entry("bob", "verification", Some("dim1"), Some("c1"), Some("pass")),
        ];
        semantics(&entries, &mut rep);
        assert_eq!(rep.checked, 2);
        assert!(rep.failures.is_empty());
    }

    #[test]
    fn happy_path_multiple_dimensions() {
        let mut rep = Report::default();
        let entries = vec![
            make_entry("alice", "assertion", Some("dim1"), Some("c1"), None),
            make_entry("bob", "assertion", Some("dim2"), Some("c2"), None),
            make_entry("cara", "verification", Some("dim1"), Some("c1"), Some("fail")),
            make_entry("dave", "verification", Some("dim2"), Some("c2"), Some("pass")),
        ];
        semantics(&entries, &mut rep);
        assert_eq!(rep.checked, 4);
        assert!(rep.failures.is_empty());
    }

    #[test]
    fn happy_path_boundary_empty() {
        let mut rep = Report::default();
        let entries: Vec<HashMap<String, Value>> = vec![];
        semantics(&entries, &mut rep);
        assert_eq!(rep.checked, 0);
        assert!(rep.failures.is_empty());
    }

    #[test]
    fn error_path_verification_without_assertion() {
        let mut rep = Report::default();
        let entries = vec![make_entry(
            "eve",
            "verification",
            Some("dim1"),
            Some("c1"),
            Some("pass"),
        )];
        semantics(&entries, &mut rep);
        assert_eq!(rep.checked, 0);
        assert!(!rep.failures.is_empty());
        assert!(rep.failures[0]
            .contains("verification without prior assertion"));
    }

    #[test]
    fn error_path_invalid_dimension() {
        let mut rep = Report::default();
        let entries = vec![
            make_entry("alice", "assertion", Some("bad_dim"), Some("c1"), None),
            make_entry("bob", "verification", Some("bad_dim"), Some("c1"), Some("pass")),
        ];
        semantics(&entries, &mut rep);
