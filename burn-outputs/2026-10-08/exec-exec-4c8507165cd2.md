# Burn execution exec-4c8507165cd2

- ts: 2026-10-08T20:44:58Z
- lane: nvidia
- task_id: task-17411ef8f26e
- kind: testgen_rs (round 8)
- objective: generate 6 unit tests for semantics in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 7d3ce49f711da0cf
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21736
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-4c8507165cd2"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-4c8507165cd2.txt

## Output excerpt

#[cfg(test)]
mod tests_semantics {
    use super::*;
    use std::collections::HashMap;

    fn make_entry(
        actor: &str,
        kind: &str,
        state: &str,
        claim_id: &str,
        result: Option<&str>,
    ) -> HashMap<String, Value> {
        let mut m = HashMap::new();
        m.insert("actor".to_string(), Value::String(actor.to_string()));
        m.insert("kind".to_string(), Value::String(kind.to_string()));
        m.insert("state".to_string(), Value::String(state.to_string()));
        m.insert("claim_id".to_string(), Value::String(claim_id.to_string()));
        if let Some(r) = result {
            m.insert("result".to_string(), Value::String(r.to_string()));
        }
        m
    }

    #[test]
    fn happy_path_empty_entries() {
        let mut rep = Report { checked: 0, fails: Vec::new() };
        semantics(&[], &mut rep);
        assert_eq!(rep.checked, 0);
        assert!(rep.fails.is_empty());
    }

    #[test]
    fn happy_path_single_assertion() {
        let mut rep = Report { checked: 0, fails: Vec::new() };
        let entry = make_entry("alice", "assertion", "dim1", "c1", None);
        semantics(&[entry], &mut rep);
        assert_eq!(rep.checked, 1);
        assert!(rep.fails.is_empty());
    }

    #[test]
    fn happy_path_assertion_then_verification() {
        let mut rep = Report { checked: 0, fails: Vec::new() };
        let assert_e = make_entry("alice", "assertion", "dim1", "c1", None);
        let verify_e = make_entry("bob", "verification", "dim1", "c1", Some("pass"));
        semantics(&[assert_e, verify_e], &mut rep);
        assert_eq!(rep.checked, 2);
        assert!(rep.fails.is_empty());
    }

    #[test]
    fn error_path_empty_actor() {
        let mut rep = Report { checked: 0, fails: Vec::new() };
        let entry = make_entry("", "assertion", "dim1", "c1", None);
        semantics(&[entry], &mut rep);
        assert!(!rep.fails.is_empty());
        assert!(rep.fails[0].contains("empty actor"));
    }

    #[test]
    fn error_path_verification_before_assertion() {
        let mut rep = Report { checked: 0, fails: Vec::new() };
        let verify_e = make_entry("alice", "verification", "dim1", "c1", Some("pass"));
        semantics(&[verify_e], &mut rep);
        assert!(!rep.fails.is_empty());
        assert!(rep.fails[0].
