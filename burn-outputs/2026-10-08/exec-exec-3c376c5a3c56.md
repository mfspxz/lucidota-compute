# Burn execution exec-3c376c5a3c56

- ts: 2026-10-08T20:18:53Z
- lane: nvidia
- task_id: task-4f18c1533f70
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for fail in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: a4b3a0f51b6a5dc1
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14197
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-3c376c5a3c56"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-3c376c5a3c56.txt

## Output excerpt

#[cfg(test)]
mod tests_fail {
    use super::*;

    #[test]
    fn test_ok_initial() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        assert!(rep.ok());
    }

    #[test]
    fn test_fail_adds_message() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        rep.fail("test".to_string());
        assert_eq!(rep.failures.len(), 1);
        assert_eq!(rep.failures[0], "test");
        assert!(rep.warnings.is_empty());
    }

    #[test]
    fn test_fail_boundary_empty_string() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        rep.fail("".to_string());
        assert_eq!(rep.failures[0], "");
    }

    #[test]
    fn test_ok_after_failure() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        rep.fail("oops".to_string());
        assert!(!rep.ok());
    }

    #[test]
    fn test_multiple_failures() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        for i in 0..1000 {
            rep.fail(format!("msg {}", i));
        }
        assert_eq!(rep.failures.len(), 1000);
        assert!(!rep.ok());
    }

    #[test]
    fn test_adversarial_large_unicode() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        let big = "🦀".repeat(10_000);
        rep.fail(big.clone());
        assert_eq!(rep.failures.len(), 1);
        assert_eq!(rep.failures[0], big);
    }
}
