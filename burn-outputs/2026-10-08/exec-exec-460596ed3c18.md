# Burn execution exec-460596ed3c18

- ts: 2026-10-08T21:01:19Z
- lane: nvidia
- task_id: task-992df966f7cc
- kind: testgen_rs (round 13)
- objective: generate 6 unit tests for fail in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: ff013e2966b28dd5
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 35300
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-460596ed3c18"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-460596ed3c18.txt

## Output excerpt

#[cfg(test)]
mod tests_fail {
    use super::Report;

    #[test]
    fn fail_adds_single_message() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        rep.fail("hello".to_string());
        assert_eq!(rep.failures, vec!["hello".to_string()]);
        assert!(rep.warnings.is_empty());
        assert!(!rep.ok());
    }

    #[test]
    fn fail_multiple_messages_preserve_order() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        rep.fail("first".to_string());
        rep.fail("second".to_string());
        rep.fail("third".to_string());
        assert_eq!(rep.failures, vec![
            "first".to_string(),
            "second".to_string(),
            "third".to_string(),
        ]);
        assert!(rep.warnings.is_empty());
        assert!(!rep.ok());
    }

    #[test]
    fn fail_empty_string_is_allowed() {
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
    fn ok_true_when_no_failures() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        assert!(rep.ok());
        rep.warn("note".to_string());
        assert!(rep.ok());
    }

    #[test]
    fn ok_false_after_any_failure() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        rep.fail("oops".to_string());
        assert!(!rep.ok());
        rep.fail("another".to_string());
        assert!(!rep.ok());
    }

    #[test]
    fn adversarial_large_message_does_not_panic() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        let big = std::iter::repeat('x').take(10_000_000).collect::<String>();
        rep.fail(big);
        assert_eq!(rep.failures.len(), 1);
        assert!(!rep.ok());
    }
}
