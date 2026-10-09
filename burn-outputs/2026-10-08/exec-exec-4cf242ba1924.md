# Burn execution exec-4cf242ba1924

- ts: 2026-10-08T20:48:21Z
- lane: nvidia
- task_id: task-d1aa6d956afe
- kind: testgen_rs (round 9)
- objective: generate 6 unit tests for semantics in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: fbe88b72de0a25aa
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 30769
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-4cf242ba1924"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-4cf242ba1924.txt

## Output excerpt

#[cfg(test)]
mod tests_semantics {
    use super::*;
    use crate::Value;
    use std::collections::HashMap;

    fn make_entry(
        actor: &str,
        kind: &str,
        state: &str,
        claim_id: &str,
        result: Option<&str>,
    ) -> HashMap<String, crate::Value> {
        let mut m = HashMap::new();
        m.insert("actor".to_string(), crate::Value::String(actor.to_string()));
        m.insert("kind".to_string(), crate::Value::String(kind.to_string()));
        m.insert("state".to_string(), crate::Value::String(state.to_string()));
        m.insert("claim_id".to_string(), crate::Value::String(claim_id.to_string()));
        if let Some(r) = result {
            m.insert("result".to_string(), crate::Value::String(r.to_string()));
        }
        m
    }

    #[test]
    fn happy_path_simple_assertion_then_verification() {
        let entries = vec![
            make_entry("alice", "assertion", "dim1", "c1", None),
            make_entry("bob", "verification", "dim1", "c1", Some("pass")),
        ];
        let mut rep = Report::default();
        semantics(&entries, &mut rep);
        assert_eq!(rep.checked, 2);
        assert!(rep.failures.is_empty());
    }

    #[test]
    fn happy_path_multiple_dimensions() {
        let entries = vec![
            make_entry("a", "assertion", "dimA", "x", None),
            make_entry("b", "assertion", "dimB", "y", None),
            make_entry("c", "verification", "dimA", "x", Some("fail")),
            make_entry("d", "verification", "dimB", "y", Some("pass")),
        ];
        let mut rep = Report::default();
        semantics(&entries, &mut rep);
        assert_eq!(rep.checked, 4);
        assert!(rep.failures.is_empty());
    }

    #[test]
    fn boundary_empty_entries() {
        let entries: Vec<HashMap<String, crate::Value>> = vec![];
        let mut rep = Report::default();
        semantics(&entries, &mut rep);
        assert_eq!(rep.checked, 0);
        assert!(rep.failures.is_empty());
    }

    #[test]
    fn error_path_verification_without_assert
