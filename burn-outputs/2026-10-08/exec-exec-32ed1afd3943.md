# Burn execution exec-32ed1afd3943

- ts: 2026-10-08T21:20:43Z
- lane: nvidia
- task_id: task-c1ffd92d0f3d
- kind: testgen_rs (round 19)
- objective: generate 6 unit tests for fail in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 4e95e50bcb384f5a
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=no, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14341
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-32ed1afd3943"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-32ed1afd3943.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_fail {
    use super::Report;

    #[test]
    fn fail_increments_failure_count() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        rep.fail("test".to_string());
        assert_eq!(rep.failures.len(), 1);
        assert_eq!(rep.failures[0], "test");
        assert!(!rep.ok());
    }

    #[test]
    fn fail_multiple_messages_preserve_order() {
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
        assert!(!rep.ok());
    }

    #[test]
    fn fail_empty_string_is_allowed() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        rep.fail("".to_string());
        assert_eq!(rep.failures, vec!["".to_string()]);
        assert!(!rep.ok());
    }

    #[test]
    fn warn_does_not_affect_failures() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        rep.warn("warning".to_string());
        assert!(rep.failures.is_empty());
        assert_eq!(rep.warnings.len(), 1);
        assert!(rep.ok());
    }

    #[test]
    fn ok_true_when_no_failures_even_with_warnings() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        rep.warn("w1".to_string());
        rep.warn("w2".to_string());
        assert!(rep.ok());
    }

    #[test]
    fn adversarial_large_message_does_not_panic() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        let big = vec![b'x'; 10_000_000]
            .into_iter()
            .map(|c| c as char)
            .collect::<String>();
        rep.fail(big.clone());
        assert_eq!(rep.failures.len(), 1);
        assert_eq!(rep.failures[0], big);
        assert!(!rep.ok());
    }
}
```
