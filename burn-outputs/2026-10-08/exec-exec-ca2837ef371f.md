# Burn execution exec-ca2837ef371f

- ts: 2026-10-08T20:14:34Z
- lane: nvidia
- task_id: task-89087b8a03b5
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for warn in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: c2a686d84f2635f5
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 20554
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-ca2837ef371f"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-ca2837ef371f.txt

## Output excerpt

#[cfg(test)]
mod tests_warn {
    use super::Report;

    #[test]
    fn warn_non_empty_message() {
        let mut rep = Report {
            warnings: Vec::new(),
            failures: Vec::new(),
            checked: 0,
        };
        rep.warn("hello".to_string());
        assert_eq!(rep.warnings, vec!["hello".to_string()]);
    }

    #[test]
    fn warn_empty_string() {
        let mut rep = Report {
            warnings: Vec::new(),
            failures: Vec::new(),
            checked: 0,
        };
        rep.warn("".to_string());
        assert_eq!(rep.warnings, vec!["".to_string()]);
    }

    #[test]
    fn warn_long_message() {
        let mut rep = Report {
            warnings: Vec::new(),
            failures: Vec::new(),
            checked: 0,
        };
        let long = "x".repeat(10_000);
        rep.warn(long.clone());
        assert_eq!(rep.warnings, vec![long]);
    }

    #[test]
    fn warn_does_not_affect_failures_or_checked() {
        let mut rep = Report {
            warnings: Vec::new(),
            failures: vec!["existing".to_string()],
            checked: 5,
        };
        let orig_failures = rep.failures.clone();
        let orig_checked = rep.checked;
        rep.warn("note".to_string());
        assert_eq!(rep.failures, orig_failures);
        assert_eq!(rep.checked, orig_checked);
        assert_eq!(rep.warnings, vec!["note".to_string()]);
    }

    #[test]
    fn warn_multiple_calls_accumulate() {
        let mut rep = Report {
            warnings: Vec::new(),
            failures: Vec::new(),
            checked: 0,
        };
        rep.warn("first".to_string());
        rep.warn("second".to_string());
        rep.warn("third".to_string());
        assert_eq!(
            rep.warnings,
            vec!["first", "second", "third"].map(|s| s.to_string())
        );
    }

    #[test]
    fn warn_adversarial_many_warnings() {
        let mut rep = Report {
            warnings: Vec::new(),
            failures: Vec::new(),
            checked: 0,
        };
        // Push a large number of short warnings to stress allocation logic.
        for i in 0..100_000 {
            rep.warn(format!("msg{}", i));
        }
        assert_eq!(rep.warnings.len(), 100_000);
        // Spot‑check a few entries to ensure they were stored correctly.
        assert_eq!(rep.warnings[0], "msg0");
        assert_eq!(rep.warnings[50_000], "msg50000");
        assert_eq!(rep.warnings[99_999], "msg99999");
    }
}
