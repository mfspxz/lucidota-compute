# Burn execution exec-328b31c8f223

- ts: 2026-10-08T20:47:58Z
- lane: nvidia
- task_id: task-02dae7084c98
- kind: testgen_rs (round 9)
- objective: generate 6 unit tests for warn in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: cae1c53e9e172593
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14190
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-328b31c8f223"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-328b31c8f223.txt

## Output excerpt

#[cfg(test)]
mod tests_warn {
    use super::*;

    #[test]
    fn warn_empty_string() {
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
    fn warn_normal_string() {
        let mut rep = Report {
            warnings: Vec::new(),
            failures: Vec::new(),
        };
        rep.warn("test warning".to_string());
        assert_eq!(rep.warnings, vec!["test warning"]);
        assert!(rep.ok());
    }

    #[test]
    fn warn_multiple_accumulates() {
        let mut rep = Report {
            warnings: Vec::new(),
            failures: Vec::new(),
        };
        rep.warn("a".to_string());
        rep.warn("b".to_string());
        rep.warn("c".to_string());
        assert_eq!(rep.warnings, vec!["a", "b", "c"]);
        assert!(rep.ok());
    }

    #[test]
    fn warn_does_not_affect_failures() {
        let mut rep = Report {
            warnings: Vec::new(),
            failures: Vec::new(),
        };
        rep.failures.push("some failure".to_string());
        assert!(!rep.ok());
        rep.warn("warning".to_string());
        assert_eq!(rep.warnings, vec!["warning"]);
        assert_eq!(rep.failures, vec!["some failure"]);
        assert!(!rep.ok());
    }

    #[test]
    fn warn_large_string() {
        let mut rep = Report {
            warnings: Vec::new(),
            failures: Vec::new(),
        };
        let big = "x".repeat(10_000);
        rep.warn(big.clone());
        assert_eq!(rep.warnings.len(), 1);
        assert_eq!(rep.warnings[0], big);
        assert!(rep.ok());
    }

    #[test]
    fn warn_adversarial_unicode_and_null_bytes() {
        let mut rep = Report {
            warnings: Vec::new(),
            failures: Vec::new(),
        };
        let s = "⚠️ \0 🚀".to_string();
        rep.warn(s.clone());
        assert_eq!(rep.warnings, vec![s]);
        assert!(rep.ok());
    }
}
