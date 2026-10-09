# Burn execution exec-ded3ba65fb52

- ts: 2026-10-08T20:57:44Z
- lane: nvidia
- task_id: task-3fa9ee24cda2
- kind: testgen_rs (round 12)
- objective: generate 6 unit tests for fail in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 892a0611557ed3a8
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15085
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-ded3ba65fb52"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-ded3ba65fb52.txt

## Output excerpt

#[cfg(test)]
mod tests_fail {
    use super::Report;

    #[test]
    fn fail_adds_message() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        rep.fail("msg".to_string());
        assert_eq!(rep.failures, vec!["msg".to_string()]);
        assert!(rep.warnings.is_empty());
        assert_eq!(rep.checked, 0);
        assert!(!rep.ok());
    }

    #[test]
    fn fail_multiple_messages() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        rep.fail("first".to_string());
        rep.fail("second".to_string());
        assert_eq!(
            rep.failures,
            vec!["first".to_string(), "second".to_string()]
        );
        assert!(!rep.ok());
    }

    #[test]
    fn fail_boundary_empty_string() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        rep.fail("".to_string());
        assert_eq!(rep.failures, vec!["".to_string()]);
        assert!(!rep.ok());
    }

    #[test]
    fn fail_does_not_panic_on_large_input() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        let big = "x".repeat(1_000_000); // 1 MiB string
        rep.fail(big.clone());
        assert_eq!(rep.failures.len(), 1);
        assert_eq!(rep.failures[0], big);
        assert!(!rep.ok());
    }

    #[test]
    fn fail_does_not_affect_warnings_or_checked() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 5,
        };
        rep.fail("oops".to_string());
        rep.fail("another".to_string());
        assert_eq!(rep.failures.len(), 2);
        assert!(rep.warnings.is_empty());
        assert_eq!(rep.checked, 5);
        assert!(!rep.ok());
    }

    #[test]
    fn fail_adversarial_hostile_caller() {
        // Hostile caller attempts to embed interior nulls and weird unicode.
        let hostile = "hello\u{0000}world\u{1F600}".to_string(); // null + emoji
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        rep.fail(hostile.clone());
        assert_eq!(rep.failures, vec![hostile]);
        assert!(!rep.ok());
    }
}
