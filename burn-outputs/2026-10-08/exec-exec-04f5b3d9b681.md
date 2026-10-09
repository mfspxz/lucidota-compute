# Burn execution exec-04f5b3d9b681

- ts: 2026-10-08T20:28:33Z
- lane: nvidia
- task_id: task-b79b897f3006
- kind: testgen_rs (round 3)
- objective: generate 6 unit tests for warn in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: de9d9d3a7fb0ced4
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 12659
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-04f5b3d9b681"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-04f5b3d9b681.txt

## Output excerpt

#[cfg(test)]
mod tests_warn {
    use super::Report;

    #[test]
    fn warn_single_message() {
        let mut rep = Report {
            warnings: Vec::new(),
            failures: Vec::new(),
            checked: 0,
        };
        rep.warn("test".to_string());
        assert_eq!(rep.warnings.len(), 1);
        assert_eq!(rep.warnings[0], "test");
        assert!(rep.ok());
    }

    #[test]
    fn warn_multiple_messages() {
        let mut rep = Report {
            warnings: Vec::new(),
            failures: Vec::new(),
            checked: 0,
        };
        rep.warn("a".to_string());
        rep.warn("b".to_string());
        rep.warn("c".to_string());
        assert_eq!(rep.warnings, vec!["a", "b", "c"]);
        assert!(rep.ok());
    }

    #[test]
    fn warn_empty_string_boundary() {
        let mut rep = Report {
            warnings: Vec::new(),
            failures: Vec::new(),
            checked: 0,
        };
        rep.warn("".to_string());
        assert_eq!(rep.warnings, vec![""]);
        assert!(rep.ok());
    }

    #[test]
    fn warn_does_not_affect_failures() {
        let mut rep = Report {
            warnings: Vec::new(),
            failures: vec!["fail".to_string()],
            checked: 0,
        };
        rep.warn("warning".to_string());
        assert!(!rep.ok());
        assert_eq!(rep.warnings, vec!["warning"]);
        assert_eq!(rep.failures, vec!["fail"]);
    }

    #[test]
    fn warn_after_clear_warnings() {
        let mut rep = Report {
            warnings: Vec::new(),
            failures: Vec::new(),
            checked: 0,
        };
        rep.warn("w1".to_string());
        rep.warnings.clear();
        assert!(rep.warnings.is_empty());
        rep.warn("w2".to_string());
        assert_eq!(rep.warnings, vec!["w2"]);
        assert!(rep.ok());
    }

    #[test]
    fn warn_adversarial_large_input() {
        let mut rep = Report {
            warnings: Vec::new(),
            failures: Vec::new(),
            checked: 0,
        };
        let huge = "x".repeat(10_000_000);
        rep.warn(huge.clone());
        assert_eq!(rep.warnings.len(), 1);
        assert_eq!(rep.warnings[0].len(), 10_000_000);
        assert!(rep.ok());
    }
}
