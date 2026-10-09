# Burn execution exec-30c73704d76d

- ts: 2026-10-08T20:54:24Z
- lane: nvidia
- task_id: task-b963526e79b2
- kind: testgen_rs (round 11)
- objective: generate 6 unit tests for fail in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 6838e3e5abb1d026
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 13418
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-30c73704d76d"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-30c73704d76d.txt

## Output excerpt

#[cfg(test)]
mod tests_fail {
    use crate::audit::Report;

    #[test]
    fn test_fail_records_message() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        rep.fail("test".to_string());
        assert_eq!(rep.failures.len(), 1);
        assert_eq!(rep.failures[0], "test");
        assert!(!rep.ok());
    }

    #[test]
    fn test_fail_empty_string() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        rep.fail("".to_string());
        assert_eq!(rep.failures.len(), 1);
        assert_eq!(rep.failures[0], "");
        assert!(!rep.ok());
    }

    #[test]
    fn test_multiple_failures() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        rep.fail("first".to_string());
        rep.fail("second".to_string());
        assert_eq!(rep.failures.len(), 2);
        assert_eq!(rep.failures[0], "first");
        assert_eq!(rep.failures[1], "second");
        assert!(!rep.ok());
    }

    #[test]
    fn test_ok_when_no_failures() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        assert!(rep.ok());
        rep.warn("warning".to_string());
        assert!(rep.ok());
    }

    #[test]
    fn test_fail_does_not_affect_warnings() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        rep.warn("w1".to_string());
        rep.fail("f1".to_string());
        rep.warn("w2".to_string());
        assert_eq!(rep.warnings.len(), 2);
        assert_eq!(rep.warnings[0], "w1");
        assert_eq!(rep.warnings[1], "w2");
        assert_eq!(rep.failures.len(), 1);
        assert!(!rep.ok());
    }

    #[test]
    fn test_adversarial_large_and_unicode_input() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        let big = "x".repeat(10_000);
        rep.fail(big.clone());
        assert_eq!(rep.failures.len(), 1);
        assert_eq!(rep.failures[0], big);
        let uni = "🚀🌟💖";
        rep.fail(uni.to_string());
        assert_eq!(rep.failures.len(), 2);
        assert_eq!(rep.failures[1], uni);
        assert!(!rep.ok());
    }
}
