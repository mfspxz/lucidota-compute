# Burn execution exec-45ac1b45f7bc

- ts: 2026-10-08T20:31:48Z
- lane: nvidia
- task_id: task-c2c71577f6fd
- kind: testgen_rs (round 4)
- objective: generate 6 unit tests for fail in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: d8ab483b01d4fc99
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 16326
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-45ac1b45f7bc"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-45ac1b45f7bc.txt

## Output excerpt

#[cfg(test)]
mod tests_fail {
    use super::*;

    #[test]
    fn test_fail_adds_message() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        rep.fail("msg".to_string());
        assert_eq!(rep.failures.len(), 1);
        assert_eq!(rep.failures[0], "msg");
    }

    #[test]
    fn test_ok_reflects_failures() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        assert!(rep.ok());
        rep.fail("x".to_string());
        assert!(!rep.ok());
    }

    #[test]
    fn test_fail_does_not_affect_warnings() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        rep.warn("w".to_string());
        rep.fail("f".to_string());
        assert_eq!(rep.warnings.len(), 1);
        assert_eq!(rep.warnings[0], "w");
        assert_eq!(rep.failures.len(), 1);
        assert_eq!(rep.failures[0], "f");
    }

    #[test]
    fn test_many_failures() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        for i in 0..500 {
            rep.fail(format!("{}", i));
        }
        assert_eq!(rep.failures.len(), 500);
        for i in 0..500 {
            assert_eq!(rep.failures[i], format!("{}", i));
        }
    }

    #[test]
    fn test_empty_failure_message() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        rep.fail("".to_string());
        assert_eq!(rep.failures.len(), 1);
        assert_eq!(rep.failures[0], "");
    }

    #[test]
    fn test_adversarial_unicode_and_control_chars() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        let msg = "🚀\n\r\t\u{0}";
        rep.fail(msg.to_string());
        assert_eq!(rep.failures.len(), 1);
        assert_eq!(rep.failures[0], msg);
    }
}
