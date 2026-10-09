# Burn execution exec-de86c5aeda0b

- ts: 2026-10-08T20:54:37Z
- lane: nvidia
- task_id: task-0cfdc615c26d
- kind: testgen_rs (round 11)
- objective: generate 6 unit tests for semantics in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: eb2e9b9814a1cca3
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 17987
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-de86c5aeda0b"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-de86c5aeda0b.txt

## Output excerpt

#[cfg(test)]
mod tests_semantics {
    use super::*;
    use std::collections::HashMap;
    use serde_json::json;

    fn make_entry(
        kind: &str,
        claim_id: &str,
        state: &str,
        actor: &str,
        result: Option<&str>,
    ) -> HashMap<String, serde_json::Value> {
        let mut m = HashMap::new();
        m.insert("actor".to_string(), json!(actor));
        m.insert("kind".to_string(), json!(kind));
        m.insert("state".to_string(), json!(state));
        m.insert("claim_id".to_string(), json!(claim_id));
        if let Some(r) = result {
            m.insert("result".to_string(), json!(r));
        }
        m
    }

    #[test]
    fn test_empty_entries() {
        let mut rep = Report::new();
        semantics(&[], &mut rep);
        assert_eq!(rep.checked, 0);
        assert!(rep.failures.is_empty());
    }

    #[test]
    fn test_valid_assertion_then_verification() {
        let mut rep = Report::new();
        let e1 = make_entry("assertion", "c1", "existence", "alice", None);
        let e2 = make_entry("verification", "c1", "existence", "bob", Some("pass"));
        semantics(&[e1, e2], &mut rep);
        assert_eq!(rep.checked, 2);
        assert!(rep.failures.is_empty());
    }

    #[test]
    fn test_boundary_dimension() {
        let mut rep = Report::new();
        let e = make_entry("assertion", "c1", "existence", "alice", None);
        semantics(&[e], &mut rep);
        assert_eq!(rep.checked, 1);
        assert!(rep.failures.is_empty());
    }

    #[test]
    fn test_missing_assertion_error() {
        let mut rep = Report::new();
        let e = make_entry("verification", "c1", "existence", "bob", Some("fail"));
        semantics(&[e], &mut rep);
        assert!(!rep.failures.is_empty());
        assert!(rep
            .failures
            .iter()
            .any(|msg| msg.contains("verification without prior assertion")));
    }

    #[test]
    fn test_invalid_dimension_error() {
        let mut rep = Report::new();
        let e = make_entry("assertion", "c1", "invalid_dim", "alice", None);
        semantics(&[e], &mut rep);
        assert!(!rep.failures.is_empty());
        assert!(rep
            .failures
            .iter()
            .any(|msg| msg.contains("invalid dimension")));
    }

    #[test]
    fn test_adversarial_malformed_input() {
        let mut rep = Report::new();
        let e1 = make_entry("assertion", "c1", "existence", "", None);
        let e2 = make_entry("verification", "", "existence", "bob", Some("pass"));
        let huge = "x".repeat(10_000);
        let e3 = make_entry("assertion", &huge, "existence", "charlie", None);
        semantics(&[e1, e2, e3], &mut rep);
        assert!(!rep.failures.is_empty());
        assert!(rep
            .failures
            .iter()
            .any(|msg| msg.contains("empty actor")));
    }
}
