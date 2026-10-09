# Burn execution exec-a23e0af3c629

- ts: 2026-10-08T20:57:59Z
- lane: nvidia
- task_id: task-102dc5bb1ab1
- kind: testgen_rs (round 12)
- objective: generate 6 unit tests for warn in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: e9493368240c72a8
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 28958
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-a23e0af3c629"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-a23e0af3c629.txt

## Output excerpt

#[cfg(test)]
mod tests_warn {
    use super::Report;

    fn make_report() -> Report {
        Report {
            warnings: Vec::new(),
            failures: Vec::new(),
            checked: 0,
        }
    }

    #[test]
    fn warn_single_message() {
        let mut rep = make_report();
        rep.warn("hello".to_string());
        assert_eq!(rep.warnings, vec!["hello"]);
    }

    #[test]
    fn warn_multiple_messages_preserves_order() {
        let mut rep = make_report();
        rep.warn("first".to_string());
        rep.warn("second".to_string());
        rep.warn("third".to_string());
        assert_eq!(rep.warnings, vec!["first", "second", "third"]);
    }

    #[test]
    fn warn_empty_string_is_allowed() {
        let mut rep = make_report();
        rep.warn("".to_string());
        assert_eq!(rep.warnings, vec![""]);
    }

    #[test]
    fn warn_does_not_affect_failures() {
        let mut rep = make_report();
        rep.failures.push("existing failure".to_string());
        rep.warn("warning".to_string());
        assert_eq!(rep.failures, vec!["existing failure"]);
    }

    #[test]
    fn warn_does_not_affect_checked() {
        let mut rep = make_report();
        rep.checked = 42;
        rep.warn("warning".to_string());
        assert_eq!(rep.checked, 42);
    }

    #[test]
    fn warn_adversarial_unicode_and_nulls() {
        let mut rep = make_report();
        let weird = "⚠️\0\u{1F600}".to_string();
        rep.warn(weird.clone());
        assert_eq!(rep.warnings, vec![weird]);
    }
}
