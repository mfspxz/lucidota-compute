# Burn execution exec-fb27f2455066

- ts: 2026-10-08T20:48:00Z
- lane: nvidia
- task_id: task-32d7599d3216
- kind: testgen_rs (round 9)
- objective: generate 6 unit tests for fail in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 512d9b2fc141abe3
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18615
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-fb27f2455066"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-fb27f2455066.txt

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
        assert_eq!(rep.failures, vec!["msg".to_string()]);
        assert!(rep.warnings.is_empty());
        assert_eq!(rep.checked, 0);
    }

    #[test]
    fn test_fail_multiple_messages() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        rep.fail("first".to_string());
        rep.fail("second".to_string());
        rep.fail("third".to_string());
        assert_eq!(
            rep.failures,
            vec!["first".to_string(), "second".to_string(), "third".to_string()]
        );
    }

    #[test]
    fn test_fail_empty_message_boundary() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        rep.fail("".to_string());
        assert_eq!(rep.failures, vec!["".to_string()]);
    }

    #[test]
    fn test_fail_does_not_affect_warnings() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        rep.warn("warning".to_string());
        rep.fail("error".to_string());
        assert_eq!(rep.warnings, vec!["warning".to_string()]);
        assert_eq!(rep.failures, vec!["error".to_string()]);
    }

    #[test]
    fn test_fail_does_not_affect_checked() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 5,
        };
        rep.fail("error".to_string());
        assert_eq!(rep.checked, 5);
    }

    #[test]
    fn test_fail_adversarial_large_input() {
        let big = vec![b'x'; 10_000_000];
        let s = String::from_utf8_lossy(&big).into_owned();
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        rep.fail(s.clone());
        assert_eq!(rep.failures.len(), 1);
        assert_eq!(rep.failures[0].len(), s.len());
    }
}
