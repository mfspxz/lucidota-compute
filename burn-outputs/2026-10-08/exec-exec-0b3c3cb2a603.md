# Burn execution exec-0b3c3cb2a603

- ts: 2026-10-08T20:38:16Z
- lane: nvidia
- task_id: task-405e267eacf9
- kind: testgen_rs (round 6)
- objective: generate 6 unit tests for warn in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: e63bd538c6da6bea
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14036
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-0b3c3cb2a603"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-0b3c3cb2a603.txt

## Output excerpt

#[cfg(test)]
mod tests_warn {
    use super::Report;

    fn empty_report() -> Report {
        Report {
            warnings: Vec::new(),
            failures: Vec::new(),
            checked: 0,
        }
    }

    #[test]
    fn warn_happy_path_single_message() {
        let mut rep = empty_report();
        rep.warn("first warning".to_string());
        assert_eq!(rep.warnings.len(), 1);
        assert_eq!(rep.warnings[0], "first warning");
        assert!(rep.ok()); // no failures added
    }

    #[test]
    fn warn_happy_path_boundary_empty_string() {
        let mut rep = empty_report();
        rep.warn("".to_string());
        assert_eq!(rep.warnings.len(), 1);
        assert_eq!(rep.warnings[0], "");
        assert!(rep.ok());
    }

    #[test]
    fn warn_happy_path_large_unicode() {
        let mut rep = empty_report();
        let big = "🦀".repeat(10_000);
        rep.warn(big.clone());
        assert_eq!(rep.warnings.len(), 1);
        assert_eq!(rep.warnings[0], big);
        assert!(rep.ok());
    }

    #[test]
    fn warn_error_path_does_not_affect_failures() {
        let mut rep = empty_report();
        rep.fail("something broke".to_string());
        rep.warn("just a warning".to_string());
        assert!(!rep.ok());
        assert_eq!(rep.failures.len(), 1);
        assert_eq!(rep.warnings.len(), 1);
    }

    #[test]
    fn warn_error_path_does_not_increment_checked() {
        let mut rep = empty_report();
        let initial = rep.checked;
        rep.warn("warning".to_string());
        assert_eq!(rep.checked, initial);
    }

    #[test]
    #[should_panic = "attempt to add with overflow"] // adversarial: try to cause overflow via huge vec
    fn warn_adversarial_excessive_warnings() {
        let mut rep = empty_report();
        // Fill warnings until capacity exceeds isize::MAX to trigger panic on push (if any)
        // In practice, we push until allocation fails; we use a loop that will panic on capacity overflow.
        let mut i = 0usize;
        loop {
            rep.warn(format!("msg{}", i));
            i += 1;
            if i % 1_000_000 == 0 && i > usize::MAX / 2 {
                // Force a panic by trying to reserve an impossible amount
                rep.warnings.reserve(usize::MAX);
            }
        }
    }
}
