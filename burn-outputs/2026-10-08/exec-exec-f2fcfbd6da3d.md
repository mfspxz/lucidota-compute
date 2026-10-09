# Burn execution exec-f2fcfbd6da3d

- ts: 2026-10-08T20:22:26Z
- lane: nvidia
- task_id: task-750c2bcc8aa2
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for semantics in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 8f109309b4c6ddda
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 26229
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-f2fcfbd6da3d"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-f2fcfbd6da3d.txt

## Output excerpt

#[cfg(test)]
mod tests_semantics {
    use super::*;
    use std::collections::HashMap;

    fn entry(
        actor: &str,
        kind: &str,
        state: Option<&str>,
        claim_id: Option<&str>,
        result: Option<&str>,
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
    fn happy_path_assertion_then_verification() {
        let mut rep = Report::default();
        let entries = vec![
            entry("alice", "assertion", Some("dim1"), Some("c1"), None),
            entry("bob", "verification", Some("dim1"), Some("c1"), Some("pass")),
        ];
        semantics(&entries, &mut rep);
        assert_eq!(rep.checked, 2);
        assert!(rep.failures.is_empty());
    }

    #[test]
    fn happy_path_boundary_empty() {
        let mut rep = Report::default();
        semantics(&[], &mut rep);
        assert_eq!(rep.checked, 0);
        assert!(rep.failures.is_empty());
    }

    #[test]
    fn happy_path_multiple_dims() {
        let mut rep = Report::default();
        let entries = vec![
            entry("a", "assertion", Some("dimA"), Some("c1"), None),
            entry("b", "assertion", Some("dimB"), Some("c2"), None),
            entry("c", "verification", Some("dimA"), Some("c1"), Some("fail")),
            entry("d", "verification", Some("dimB"), Some("c2"), Some("pass")),
        ];
        semantics(&entries, &mut rep);
        assert_eq!(rep.checked, 4);
        assert!(rep.failures.is_empty());
    }

    #[test]
    fn error
