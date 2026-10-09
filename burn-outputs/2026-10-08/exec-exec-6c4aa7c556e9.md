# Burn execution exec-6c4aa7c556e9

- ts: 2026-10-08T20:11:23Z
- lane: nvidia
- task_id: task-10ad7fcb6c0b
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for semantics in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: e18eae704a7efb35
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15754
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-6c4aa7c556e9"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-6c4aa7c556e9.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_semantics {
    use super::*;
    use crate::{Map, Value, Report};

    fn entry(
        actor: &str,
        kind: &str,
        state: &str,
        claim_id: &str,
        result: Option<&str>,
    ) -> Map<String, Value> {
        let mut m = Map::new();
        m.insert("actor".to_string(), Value::String(actor.to_string()));
        m.insert("kind".to_string(), Value::String(kind.to_string()));
        m.insert("state".to_string(), Value::String(state.to_string()));
        m.insert("claim_id".to_string(), Value::String(claim_id.to_string()));
        if let Some(r) = result {
            m.insert("result".to_string(), Value::String(r.to_string()));
        }
        m
    }

    fn new_report() -> Report {
        Report {
            checked: 0,
            failures: Vec::new(),
        }
    }

    #[test]
    fn happy_path_simple_assertion_then_verification() {
        let entries = vec![
            entry("alice", "assertion", "consistency", "c1", None),
            entry("bob",   "verification", "consistency", "c1", Some("pass")),
        ];
        let mut rep = new_report();
        semantics(&entries, &mut rep);
        assert_eq!(rep.checked, 2);
        assert!(rep.failures.is_empty());
    }

    #[test]
    fn happy_path_multiple_dimensions_and_order() {
        let entries = vec![
            entry("alice", "assertion", "availability", "c2", None),
            entry("alice", "assertion", "confidentiality", "c2", None),
            entry("bob",   "verification", "availability", "c2", Some("fail")),
            entry("bob",   "verification", "confidentiality", "c2", Some("pass")),
        ];
        let mut rep = new_report();
        semantics(&entries, &mut rep);
        assert_eq!(rep.checked, 4);
        assert!(rep.failures.is_empty());
    }

    #[test]
    fn happy_path_boundary_empty_input() {
        let entries: Vec<Map<String, Value>> = vec![];
        let mut rep = new_report();
        semantics(&entries, &mut rep);
        assert_eq!(rep.checked, 0);
        assert!(rep.failures.is_empty());
    }

    #[test]
    fn error_path_verification_without_prior_assertion() {
        let entries = vec![
            entry("attacker", "verification", "integrity", "c3", Some("pass")),
        ];
        let mut rep = new_report();
        semantics(&entries, &mut rep);
        assert_eq!(rep.checked, 0);
        assert!(!rep.failures.is_empty());
        assert!(rep.failures[0].contains("verification without prior assertion"));
    }

    #[test]
    fn error_path_stale_verification_detected_on_assertion() {
        // assertion -> verification -> new assertion (should flag stale verification)
        let entries = vec![
            entry("alice", "assertion", "consistency", "c4", None),
            entry("bob",   "verification", "consistency", "c4", Some("pass")),
            entry("alice", "assertion", "consistency", "c4", None), // triggers stale verification
        ];
        let mut rep =
