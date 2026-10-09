# Burn execution exec-e5081370c04b

- ts: 2026-10-08T20:22:17Z
- lane: nvidia
- task_id: task-cb24e9afc60b
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for fail in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 90ecb2e55bb4597f
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 25109
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-e5081370c04b"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-e5081370c04b.txt

## Output excerpt

#[cfg(test)]
mod tests_fail {
    use super::*;

    #[test]
    fn test_fail_single_message() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        rep.fail("msg".to_string());
        assert_eq!(rep.failures.len(), 1);
        assert_eq!(rep.failures[0], "msg");
        assert!(!rep.ok());
    }

    #[test]
    fn test_fail_multiple_messages() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        rep.fail("a".to_string());
        rep.fail("b".to_string());
        rep.fail("c".to_string());
        assert_eq!(rep.failures, vec!["a", "b", "c"]);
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
        rep.fail("oops".to_string());
        assert!(!rep.ok());
        let mut rep2 = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        assert!(rep2.ok());
    }

    #[test]
    fn test_fail_does_not_affect_warnings() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        rep.warn("warn".to_string());
        rep.fail("fail".to_string());
        assert_eq!(rep.warnings.len(), 1);
        assert_eq!(rep.warnings[0], "warn");
        assert_eq!(rep.failures.len(), 1);
        assert_eq!(rep.failures[0], "fail");
    }

    #[test]
    fn test_fail_with_empty_string() {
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
    fn test_fail_large_input_adversarial() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        let huge = "z".repeat(10_000_000); // 10 MB
        rep.fail(huge.clone());
        assert_eq!(rep.failures.len(), 1);
        assert_eq!(rep.failures[0].len(), 10_000_000);
        assert!(!rep.ok());
    }
}
