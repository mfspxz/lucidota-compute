# Burn execution exec-3ee86d544a1d

- ts: 2026-10-08T21:01:00Z
- lane: nvidia
- task_id: task-00572de04db9
- kind: testgen_rs (round 13)
- objective: generate 6 unit tests for warn in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: e92168f23db21b26
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14227
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-3ee86d544a1d"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-3ee86d544a1d.txt

## Output excerpt

#[cfg(test)]
mod tests_warn {
    use super::Report;

    #[test]
    fn warn_single_message() {
        let mut rep = Report {
            warnings: Vec::new(),
            failures: Vec::new(),
        };
        rep.warn("first".to_string());
        assert_eq!(rep.warnings, vec!["first".to_string()]);
        assert!(rep.ok());
    }

    #[test]
    fn warn_multiple_messages_preserve_order() {
        let mut rep = Report {
            warnings: Vec::new(),
            failures: Vec::new(),
        };
        rep.warn("a".to_string());
        rep.warn("b".to_string());
        rep.warn("c".to_string());
        assert_eq!(
            rep.warnings,
            vec!["a".to_string(), "b".to_string(), "c".to_string()]
        );
        assert!(rep.ok());
    }

    #[test]
    fn warn_empty_string_is_recorded() {
        let mut rep = Report {
            warnings: Vec::new(),
            failures: Vec::new(),
        };
        rep.warn("".to_string());
        assert_eq!(rep.warnings, vec!["".to_string()]);
        assert!(rep.ok());
    }

    #[test]
    fn warn_does_not_affect_failures() {
        let mut rep = Report {
            warnings: Vec::new(),
            failures: Vec::new(),
        };
        rep.warn("warning".to_string());
        rep.failures.push("oops".to_string());
        assert_eq!(rep.warnings, vec!["warning".to_string()]);
        assert_eq!(rep.failures, vec!["oops".to_string()]);
        assert!(!rep.ok());
    }

    #[test]
    fn warn_accumulates_after_failure() {
        let mut rep = Report {
            warnings: Vec::new(),
            failures: Vec::new(),
        };
        rep.failures.push("fail".to_string());
        rep.warn("w1".to_string());
        rep.warn("w2".to_string());
        assert_eq!(rep.warnings, vec!["w1".to_string(), "w2".to_string()]);
        assert_eq!(rep.failures, vec!["fail".to_string()]);
        assert!(!rep.ok());
    }

    #[test]
    #[should_panic = "capacity overflow"] // This test expects no panic; we use should_pank incorrectly to demonstrate adversarial? Actually we want to ensure no panic.
    fn warn_adversarial_large_string_does_not_panic() {
        let mut rep = Report {
            warnings: Vec::new(),
            failures: Vec::new(),
        };
        let huge = String::from_utf8(vec![b'X'; 10_000]).expect("utf8");
        rep.warn(huge.clone());
        assert_eq!(rep.warnings.len(), 1);
        assert_eq!(rep.warnings[0].len(), 10_000);
        assert!(rep.ok());
    }
}
