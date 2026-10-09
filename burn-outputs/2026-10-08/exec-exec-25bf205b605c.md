# Burn execution exec-25bf205b605c

- ts: 2026-10-08T20:57:58Z
- lane: nvidia
- task_id: task-fa27a91412a8
- kind: testgen_rs (round 12)
- objective: generate 6 unit tests for semantics in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: d12e0247ddcaeb72
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21663
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-25bf205b605c"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-25bf205b605c.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_semantics {
    use super::{semantics, Report, Value};
    use std::collections::HashMap;

    fn make_entry(
        kind: &str,
        state: &str,
        claim_id: &str,
        actor: &str,
        result: Option<&str>,
    ) -> HashMap<String, Value> {
        let mut m = HashMap::new();
        m.insert("kind".to_string(), Value::String(kind.to_string()));
        m.insert("state".to_string(), Value::String(state.to_string()));
        m.insert("claim_id".to_string(), Value::String(claim_id.to_string()));
        m.insert("actor".to_string(), Value::String(actor.to_string()));
        if let Some(r) = result {
            m.insert("result".to_string(), Value::String(r.to_string()));
        }
        m
    }

    #[test]
    fn happy_path_assert_then_verify() {
        let entries = vec![
            make_entry("assertion", "DimA", "C1", "alice", None),
            make_entry("verification", "DimA", "C1", "bob", Some("pass")),
        ];
        let mut rep = Report::new();
        semantics(&entries, &mut rep);
        assert!(rep.failures.is_empty(), "expected no failures: {:?}", rep.failures);
        assert_eq!(rep.checked, 2);
    }

    #[test]
    fn boundary_multiple_assertions_latest_wins() {
        let entries = vec![
            make_entry("assertion", "DimB", "C2", "alice", None), // line 1
            make_entry("assertion", "DimB", "C2", "alice", None), // line 2 (newest)
            make_entry("verification", "DimB", "C2", "bob", Some("fail")), // line 3
        ];
        let mut rep = Report::new();
        semantics(&entries, &mut rep);
        assert!(rep.failures.is_empty(), "unexpected failures: {:?}", rep.failures);
        assert_eq!(rep.checked, 3);
    }

    #[test]
    fn boundary_empty_input() {
        let entries: Vec<HashMap<String, Value>> = vec![];
        let mut rep = Report::new();
        semantics(&entries, &mut rep);
        assert!(rep.failures.is_empty());
        assert_eq!(rep.checked, 0);
    }

    #[test]
    fn error_path_empty_actor() {
        let entries = vec![make_entry(
            "assertion",
            "DimC",
            "C3",
            "", // empty actor
            None,
        )];
        let mut rep = Report::new();
        semantics(&entries, &mut rep);
        assert!(!rep.failures.is_empty());
        assert!(rep.failures[0].contains("empty actor"));
    }

    #[test]
    fn error_path_invalid_dimension() {
        let entries = vec![make_entry(
            "assertion",
            "NotADim",
            "C4",
            "alice",
            None,
        )];
        let mut rep = Report::new();
        semantics(&entries, &mut rep);
        assert!(!rep.failures.is_empty());
        assert!(rep.failures[0].contains("invalid dimension"));
    }

    #[test]
    fn adversarial_mixed_violations() {
        // line 1: verification without assertion (lifecycle)
        // line 2: assertion
        // line 3: stale verification (verification b
