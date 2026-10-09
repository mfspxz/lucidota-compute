# Burn execution exec-c2d2fb8d63bc

- ts: 2026-10-08T20:11:18Z
- lane: nvidia
- task_id: task-090a1dc1954b
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for warn in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 942a14577f887db9
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 17015
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-c2d2fb8d63bc"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-c2d2fb8d63bc.txt

## Output excerpt

#[cfg(test)]
mod tests_warn {
    use super::Report;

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
    fn warn_normal_string() {
        let mut rep = Report {
            warnings: Vec::new(),
            failures: Vec::new(),
            checked: 0,
        };
        rep.warn("hello".to_string());
        assert_eq!(rep.warnings, vec!["hello".to_string()]);
    }

    #[test]
    fn warn_multiple_calls() {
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
            vec![
                "first".to_string(),
                "second".to_string(),
                "third".to_string()
            ]
        );
    }

    #[test]
    fn warn_does_not_affect_failures() {
        let mut rep = Report {
            warnings: Vec::new(),
            failures: Vec::new(),
            checked: 0,
        };
        rep.warn("warning".to_string());
        assert!(rep.failures.is_empty());
    }

    #[test]
    fn warn_does_not_affect_checked() {
        let mut rep = Report {
            warnings: Vec::new(),
            failures: Vec::new(),
            checked: 0,
        };
        let before = rep.checked;
        rep.warn("warning".to_string());
        assert_eq!(rep.checked, before);
    }

    #[test]
    fn warn_adversarial_unicode_and_null() {
        let mut rep = Report {
            warnings: Vec::new(),
            failures: Vec::new(),
            checked: 0,
        };
        let s = "☃\0☃".to_string(); // Unicode snowman with interior null
        rep.warn(s.clone());
        assert_eq!(rep.warnings, vec![s]);
    }
}
