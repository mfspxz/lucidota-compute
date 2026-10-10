# Burn execution exec-41b4e29c16a3

- ts: 2026-10-09T20:11:52Z
- lane: nvidia
- task_id: task-0aa352fcfd2f
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for warn in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: dc0df8ba49cea7b5
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=no, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14452
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-41b4e29c16a3"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-41b4e29c16a3.txt

## Output excerpt

#[cfg(test)]
mod tests_warn {
    use crate::audit::Report;

    #[test]
    fn warn_adds_single_message() {
        let mut rep = Report {
            warnings: Vec::new(),
            failures: Vec::new(),
            checked: 0,
        };
        rep.warn("hello".to_string());
        assert_eq!(rep.warnings, vec!["hello".to_string()]);
    }

    #[test]
    fn warn_accumulates_multiple() {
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
    fn warn_allows_empty_string() {
        let mut rep = Report {
            warnings: Vec::new(),
            failures: Vec::new(),
            checked: 0,
        };
        rep.warn("".to_string());
        assert_eq!(rep.warnings, vec!["".to_string()]);
    }

    #[test]
    fn warn_does_not_affect_failures() {
        let mut rep = Report {
            warnings: Vec::new(),
            failures: Vec::new(),
            checked: 0,
        };
        // Simulate a failure
        rep.failures.push("something went wrong".to_string());
        rep.warn("just a warning".to_string());
        assert!(!rep.ok()); // failures still present
        assert_eq!(rep.warnings, vec!["just a warning".to_string()]);
    }

    #[test]
    fn warn_many_times_does_not_panic() {
        let mut rep = Report {
            warnings: Vec::new(),
            failures: Vec::new(),
            checked: 0,
        };
        for i in 0..5000 {
            rep.warn(format!("msg {}", i));
        }
        assert_eq!(rep.warnings.len(), 5000);
        assert_eq!(
            rep.warnings.last(),
            Some(&"msg 4999".to_string())
        );
    }

    #[test]
    fn warn_adversarial_long_unicode() {
        let mut rep = Report {
            warnings: Vec::new(),
            failures: Vec::new(),
            checked: 0,
        };
        let huge = "🌟".repeat(20_000); // ~80KB UTF-8
        rep.warn(huge.clone());
        assert_eq!(rep.warnings, vec![huge]);
    }
}
