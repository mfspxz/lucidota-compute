# Burn execution exec-733d74f2cf05

- ts: 2026-10-08T20:41:45Z
- lane: nvidia
- task_id: task-2b61e156a454
- kind: testgen_rs (round 7)
- objective: generate 6 unit tests for semantics in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 54ae96ded2d98e11
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 23480
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-733d74f2cf05"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-733d74f2cf05.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_semantics {
    use super::*;
    use crate::Report;
    use crate::model;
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
    fn happy_path_single_assertion_then_verification() {
        let mut rep = Report::default();
        let entries = vec![
            entry("alice", "assertion", Some("policy"), Some("c1"), None),
            entry("bob", "verification", Some("policy"), Some("c1"), Some("pass")),
        ];
        semantics(&entries, &mut rep);
        assert_eq!(rep.checked, 2);
        assert!(rep.failures.is_empty());
    }

    #[test]
    fn happy_path_multiple_dimensions_interleaved() {
        let mut rep = Report::default();
        let entries = vec![
            entry("alice", "assertion", Some("policy"), Some("c1"), None),
            entry("alice", "assertion", Some("runtime"), Some("c2"), None),
            entry("bob", "verification", Some("policy"), Some("c1"), Some("fail")),
            entry("bob", "verification", Some("runtime"), Some("c2"), Some("pass")),
        ];
        semantics(&entries, &mut rep);
        assert_eq!(rep.checked, 4);
        assert!(rep.failures.is_empty());
    }

    #[test]
    fn boundary_max_line_numbers_in_messages() {
        // Use many entries to ensure line numbers in failure messages are correct.
        let mut rep = Report::default();
        let mut entries = Vec::new();
        for i in 0..1000 {
            let kind = if i % 2 == 0 { "assertion" } else { "verification" };
            let state = if i % 2 == 0 { Some("policy") } else { None };
            let claim_id = if i % 2 == 0 { Some("c1") } else { Some("c1") };
            let result = if i % 2 == 0 { None } else { Some("pass") };
            entries.entry(
                format!("actor{}", i % 10),
                kind,
                state,
                claim_id,
                result,
            ));
        }
        // Introduce a lifecycle violation at line 500 (verification without prior assertion)
        entries[499] = entry(
            "actor9",
            "verification",
            Some("policy"),
            Some("c999"),
            Some("pass"),
        );
        semantics(&entries, &mut rep);
        assert_eq!(rep.checked, 1000);
        assert_eq!(rep.failu
