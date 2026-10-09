# Burn execution exec-3810fc6c7280

- ts: 2026-10-08T21:07:37Z
- lane: nvidia
- task_id: task-0ee151d0195c
- kind: testgen_rs (round 15)
- objective: generate 6 unit tests for fail in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 6aed8a81e0fbd249
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 17295
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-3810fc6c7280"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-3810fc6c7280.txt

## Output excerpt

#[cfg(test)]
mod tests_fail {
    use super::*;

    #[test]
    fn fail_happy_empty_message() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        rep.fail(String::new());
        assert_eq!(rep.failures.len(), 1);
        assert_eq!(rep.failures[0], "");
        assert!(!rep.ok());
    }

    #[test]
    fn fail_happy_nonempty_message() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        rep.fail("test".to_string());
        assert_eq!(rep.failures, vec!["test".to_string()]);
        assert!(!rep.ok());
    }

    #[test]
    fn fail_boundary_long_message() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        let long = "a".repeat(10_000);
        rep.fail(long.clone());
        assert_eq!(rep.failures, vec![long]);
        assert!(!rep.ok());
    }

    #[test]
    fn fail_error_path_warnings_unchanged() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: vec!["warn".to_string()],
            checked: 0,
        };
        rep.fail("oops".to_string());
        assert_eq!(rep.warnings, vec!["warn".to_string()]);
        assert_eq!(rep.failures, vec!["oops".to_string()]);
        assert!(!rep.ok());
    }

    #[test]
    fn fail_error_path_multiple_calls() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        rep.fail("first".to_string());
        rep.fail("second".to_string());
        assert_eq!(
            rep.failures,
            vec!["first".to_string(), "second".to_string()]
        );
        assert!(!rep.ok());
    }

    #[test]
    fn fail_adversarial_null_bytes() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        let mut s = String::with_capacity(2);
        s.push('a');
        s.push('\0');
        rep.fail(s);
        assert_eq!(rep.failures.len(), 1);
        assert_eq!(rep.failures[0], "a\u{0000}");
        assert!(!rep.ok());
    }
}
