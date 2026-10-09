# Burn execution exec-7917312e8dca

- ts: 2026-10-08T20:19:08Z
- lane: nvidia
- task_id: task-95fc70839e2f
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for warn in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 0210f4ae72caced9
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 27587
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-7917312e8dca"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-7917312e8dca.txt

## Output excerpt

#[cfg(test)]
mod tests_warn {
    use super::Report;

    #[test]
    fn test_warn_single() {
        let mut rep = Report {
            warnings: Vec::new(),
            failures: Vec::new(),
        };
        rep.warn("hello".to_string());
        assert_eq!(rep.warnings.len(), 1);
        assert_eq!(rep.warnings[0], "hello");
        assert!(rep.ok());
    }

    #[test]
    fn test_warn_multiple() {
        let mut rep = Report {
            warnings: Vec::new(),
            failures: Vec::new(),
        };
        for i in 0..100 {
            rep.warn(format!("msg {}", i));
        }
        assert_eq!(rep.warnings.len(), 100);
        assert!(rep.ok());
    }

    #[test]
    fn test_warn_empty_string() {
        let mut rep = Report {
            warnings: Vec::new(),
            failures: Vec::new(),
        };
        rep.warn("".to_string());
        assert_eq!(rep.warnings.len(), 1);
        assert_eq!(rep.warnings[0], "");
        assert!(rep.ok());
    }

    #[test]
    fn test_warn_does_not_clear_failures() {
        let mut rep = Report {
            warnings: Vec::new(),
            failures: Vec::new(),
        };
        rep.fail("something went wrong".to_string());
        assert!(!rep.ok());
        rep.warn("just a warning".to_string());
        assert!(!rep.ok());
        assert_eq!(rep.warnings.len(), 1);
        assert_eq!(rep.failures.len(), 1);
    }

    #[test]
    fn test_warn_after_many_failures() {
        let mut rep = Report {
            warnings: Vec::new(),
            failures: Vec::new(),
        };
        for _ in 0..5 {
            rep.fail("fail".to_string());
        }
        assert!(!rep.ok());
        rep.warn("warning after failures".to_string());
        assert!(!rep.ok());
        assert_eq!(rep.warnings.len(), 1);
        assert_eq!(rep.failures.len(), 5);
    }

    #[test]
    fn test_warn_adversarial_unicode() {
        let mut rep = Report {
            warnings: Vec::new(),
            failures: Vec::new(),
        };
        let s = "\u{0000}😀
