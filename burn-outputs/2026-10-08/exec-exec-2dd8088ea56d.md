# Burn execution exec-2dd8088ea56d

- ts: 2026-10-08T21:20:42Z
- lane: nvidia
- task_id: task-2be1b9b967d5
- kind: testgen_rs (round 19)
- objective: generate 6 unit tests for warn in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: e37cc06801492256
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=no, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 11456
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-2dd8088ea56d"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-2dd8088ea56d.txt

## Output excerpt

#[cfg(test)]
mod tests_warn {
    use super::Report;

    #[test]
    fn test_warn_empty_message() {
        let mut rep = Report::default();
        rep.warn(String::new());
        assert_eq!(rep.warnings.len(), 1);
        assert_eq!(rep.warnings[0], "");
        assert!(rep.ok());
    }

    #[test]
    fn test_warn_single_message() {
        let mut rep = Report::default();
        rep.warn("hello".to_string());
        assert_eq!(rep.warnings, vec!["hello".to_string()]);
        assert!(rep.ok());
    }

    #[test]
    fn test_warn_boundary_long_message() {
        let mut rep = Report::default();
        let long = "x".repeat(10_000);
        rep.warn(long.clone());
        assert_eq!(rep.warnings, vec![long]);
        assert!(rep.ok());
    }

    #[test]
    fn test_warn_does_not_affect_failures() {
        let mut rep = Report::default();
        rep.fail("oops".to_string());
        rep.warn("warning".to_string());
        assert!(!rep.ok());
        assert_eq!(rep.warnings.len(), 1);
        assert_eq!(rep.failures.len(), 1);
    }

    #[test]
    fn test_warn_multiple_messages_order() {
        let mut rep = Report::default();
        rep.warn("first".to_string());
        rep.warn("second".to_string());
        assert_eq!(rep.warnings, vec!["first".to_string(), "second".to_string()]);
        assert!(rep.ok());
    }

    #[test]
    fn test_warn_adversarial_many_warnings() {
        let mut rep = Report::default();
        for i in 0..100_000 {
            rep.warn(format!("warning {}", i));
        }
        assert_eq!(rep.warnings.len(), 100_000);
        assert_eq!(rep.warnings[0], "warning 0");
        assert_eq!(rep.warnings[99_999], "warning 99999");
        assert!(rep.ok());
    }
}
