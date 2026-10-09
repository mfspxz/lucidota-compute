# Burn execution exec-930b1c4ad752

- ts: 2026-10-08T20:34:59Z
- lane: nvidia
- task_id: task-612e7bef4104
- kind: testgen_rs (round 5)
- objective: generate 6 unit tests for fail in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: f1fe25f68049ee3f
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 13347
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-930b1c4ad752"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-930b1c4ad752.txt

## Output excerpt

#[cfg(test)]
mod tests_fail {
    use super::Report;

    #[test]
    fn test_fail_records_message() {
        let mut rep = Report::default();
        rep.fail("test".to_string());
        assert_eq!(rep.failures, vec!["test".to_string()]);
        assert!(!rep.ok());
    }

    #[test]
    fn test_fail_multiple_boundary() {
        let mut rep = Report::default();
        for i in 0..100 {
            rep.fail(format!("msg {}", i));
        }
        assert_eq!(rep.failures.len(), 100);
        assert!(!rep.ok());
        // ensure ordering preserved
        for (i, f) in rep.failures.iter().enumerate() {
            assert_eq!(f, &format!("msg {}", i));
        }
    }

    #[test]
    fn test_ok_when_only_warnings() {
        let mut rep = Report::default();
        rep.warn("warning".to_string());
        rep.warn("another".to_string());
        assert!(rep.ok());
        assert_eq!(rep.warnings.len(), 2);
        assert!(rep.failures.is_empty());
    }

    #[test]
    fn test_fail_does_not_affect_warnings() {
        let mut rep = Report::default();
        rep.warn("w".to_string());
        rep.fail("f".to_string());
        assert_eq!(rep.warnings, vec!["w".to_string()]);
        assert_eq!(rep.failures, vec!["f".to_string()]);
        assert!(!rep.ok());
    }

    #[test]
    fn test_ok_false_after_any_failure() {
        let mut rep = Report::default();
        assert!(rep.ok());
        rep.fail("oops".to_string());
        assert!(!rep.ok());
        // adding more failures should not flip back to true
        rep.fail("another".to_string());
        assert!(!rep.ok());
    }

    #[test]
    fn test_fail_adversarial_long_input() {
        let mut rep = Report::default();
        let huge = "x".repeat(10_000);
        rep.fail(huge.clone());
        assert_eq!(rep.failures, vec![huge]);
        assert!(!rep.ok());
        // ensure no panic on subsequent ops
        rep.warn("w".to_string());
        assert_eq!(rep.warnings, vec!["w".to_string()]);
    }
}
