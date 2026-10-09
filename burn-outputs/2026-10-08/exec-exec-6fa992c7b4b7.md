# Burn execution exec-6fa992c7b4b7

- ts: 2026-10-08T20:51:17Z
- lane: nvidia
- task_id: task-6f44f6bfde76
- kind: testgen_rs (round 10)
- objective: generate 6 unit tests for semantics in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: c2f0fbd30f9a51f3
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 13188
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-6fa992c7b4b7"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-6fa992c7b4b7.txt

## Output excerpt

#[cfg(test)]
mod tests_semantics {
    use super::*;
    use serde_json::Value;
    use std::collections::HashMap;

    type Map = HashMap<String, Value>;

    fn make_entry(
        kind: &str,
        claim_id: &str,
        state: &str,
        result: Option<&str>,
        actor: Option<&str>,
    ) -> Map {
        let mut m = Map::new();
        m.insert("kind".to_string(), Value::String(kind.to_string()));
        m.insert("claim_id".to_string(), Value::String(claim_id.to_string()));
        m.insert("state".to_string(), Value::String(state.to_string()));
        if let Some(r) = result {
            m.insert("result".to_string(), Value::String(r.to_string()));
        }
        if let Some(a) = actor {
            m.insert("actor".to_string(), Value::String(a.to_string()));
        } else {
            m.insert("actor".to_string(), Value::String("".to_string()));
        }
        m
    }

    #[test]
    fn happy_path_simple_assertion_then_verification() {
        let entries = vec![
            make_entry("assertion", "c1", "dimA", None, Some("alice")),
            make_entry("verification", "c1", "dimA", Some("pass"), Some("bob")),
        ];
        let mut rep = Report::new();
        semantics(&entries, &mut rep);
        assert_eq!(rep.checked, 2);
        assert!(rep.failures.is_empty());
    }

    #[test]
    fn happy_path_multiple_dims_and_claims() {
        let entries = vec![
            make_entry("assertion", "c1", "dimA", None, Some("a")),
            make_entry("assertion", "c2", "dimB", None, Some("b")),
            make_entry("verification", "c1", "dimA", Some("fail"), Some("c")),
            make_entry("verification", "c2", "dimB", Some("pass"), Some("d")),
        ];
        let mut rep = Report::new();
        semantics(&entries, &mut rep);
        assert_eq!(rep.checked, 4);
        assert!(rep.failures.is_empty());
    }

    #[test]
    fn boundary_empty_entries() {
        let entries: Vec<Map> = vec![];
        let mut rep = Report::new();
        semantics(&entries, &mut rep);
        assert_eq!(rep.checked, 0);
        assert!(rep.failures.is_empty());
    }

    #[test]
    fn error_path_verification_before_assertion() {
        let entries = vec![make_entry(
            "verification",
            "c1",
            "dimA",
            Some("pass"),
            Some("attacker"),
        )];
        let mut rep = Report::new();
        semantics(&entries, &mut rep);
        assert_eq!(rep.checked, 0);
        assert!(rep.failures.iter().any(|msg| msg.contains("verification without prior assertion")));
    }

    #[test]
    fn error_path_invalid_dimension() {
        let entries = vec![make_entry(
            "assertion",
            "c1",
            "invalidDim",
            None,
            Some("user"),
        )];
        let mut rep = Report::new();
        semantics(&entries, &mut rep);
        assert_eq!(rep.checked, 0);
        assert!(rep.failures.iter().any(|msg| msg.contains("invalid dimension")))
