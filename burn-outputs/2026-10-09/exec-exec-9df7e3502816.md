# Burn execution exec-9df7e3502816

- ts: 2026-10-09T04:43:36Z
- lane: nvidia
- task_id: task-69f059da268d
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for semantics in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: c42cb6c6abcaaf69
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=no, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 22215
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-9df7e3502816"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-9df7e3502816.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_semantics {
    use super::*;
    use std::collections::HashMap;

    type Map = HashMap<String, String>;

    fn empty_report() -> Report {
        Report::new()
    }

    #[test]
    fn happy_path_assertion_then_verification() {
        let mut rep = empty_report();
        let mut entries = Vec::new();

        let mut assertion = Map::new();
        assertion.insert("actor".to_string(), "alice".to_string());
        assertion.insert("kind".to_string(), "assertion".to_string());
        assertion.insert("state".to_string(), "dim1".to_string());
        assertion.insert("claim_id".to_string(), "c1".to_string());
        entries.push(assertion);

        let mut verification = assertion.clone();
        verification.insert("kind".to_string(), "verification".to_string());
        verification.insert("result".to_string(), "ok".to_string());
        entries.push(verification);

        semantics(&entries, &mut rep);
        assert_eq!(rep.checked, 2);
        assert!(rep.failures.is_empty());
    }

    #[test]
    fn happy_path_multiple_dimensions() {
        let mut rep = empty_report();
        let mut entries = Vec::new();

        for (i, dim) in ["dimA", "dimB", "dimC"].iter().enumerate() {
            let mut assertion = Map::new();
            assertion.insert("actor".to_string(), format!("actor{}", i));
            assertion.insert("kind".to_string(), "assertion".to_string());
            assertion.insert("state".to_string(), (*dim).to_string());
            assertion.insert("claim_id".to_string(), "claimX".to_string());
            entries.push(assertion);

            let mut verification = assertion.clone();
            verification.insert("kind".to_string(), "verification".to_string());
            verification.insert("result".to_string(), "ok".to_string());
            entries.push(verification);
        }

        semantics(&entries, &mut rep);
        assert_eq!(rep.checked, 6);
        assert!(rep.failures.is_empty());
    }

    #[test]
    fn happy_path_empty_input() {
        let mut rep = empty_report();
        let entries: Vec<Map> = Vec::new();
        semantics(&entries, &mut rep);
        assert_eq!(rep.checked, 0);
        assert!(rep.failures.is_empty());
    }

    #[test]
    fn error_path_verification_without_assertion() {
        let mut rep = empty_report();
        let mut entries = Vec::new();

        let mut verification = Map::new();
        verification.insert("actor".to_string(), "bob".to_string());
        verification.insert("kind".to_string(), "verification".to_string());
        verification.insert("state".to_string(), "dim1".to_string());
        verification.insert("claim_id".to_string(), "c1".to_string());
        verification.insert("result".to_string(), "fail".to_string());
        entries.push(verification);

        semantics(&entries, &mut rep);
        assert_eq!(rep.checked, 0);
        assert!(!rep.failures.is_empty());
        assert!(rep.failures[0].contains("v
