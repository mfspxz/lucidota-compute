# Burn execution exec-57d60ec271a3

- ts: 2026-10-08T20:11:21Z
- lane: nvidia
- task_id: task-7918fea73add
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for fail in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 2a282a1c493acdf3
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21854
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-57d60ec271a3"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-57d60ec271a3.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_fail {
    use super::Report;

    #[test]
    fn fail_adds_one_failure() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        rep.fail("test message".to_string());
        assert_eq!(rep.failures.len(), 1);
        assert_eq!(rep.failures[0], "test message");
        assert!(!rep.ok());
    }

    #[test]
    fn fail_with_empty_string_is_recorded() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        rep.fail("".to_string());
        assert_eq!(rep.failures, vec![""]);
        assert!(!rep.ok());
    }

    #[test]
    fn fail_handles_unicode_and_whitespace() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        let msg = "✓ τëст 🚀  \t\n".to_string();
        rep.fail(msg.clone());
        assert_eq!(rep.failures, vec![msg]);
        assert!(!rep.ok());
    }

    #[test]
    fn fail_does_not_affect_warnings_or_checked() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 5,
        };
        rep.warn("warning".to_string());
        rep.fail("oops".to_string());
        assert_eq!(rep.warnings, vec!["warning"]);
        assert_eq!(rep.checked, 5);
        assert_eq!(rep.failures, vec!["oops"]);
        assert!(!rep.ok());
    }

    #[test]
    fn fail_preserves_insertion_order() {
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
            vec![
                "first".to_string(),
                "second".to_string(),
                "third".to_string()
            ]
        );
        assert!(!rep.ok());
    }

    #[test]
    fn fail_adversarial_large_and_weird_input() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        let big: String = std::iter::repeat('取')
            .take(10_000)
            .collect();
        let weird = format!("{}\0{}", big, "😈");
        rep.fail(weird.clone());
        assert_eq!(rep.failures, vec![weird]);
        assert!(!rep.ok());
    }
}
```
