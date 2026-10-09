# Burn execution exec-9ec03e9cbf88

- ts: 2026-10-08T20:14:30Z
- lane: nvidia
- task_id: task-6d16d077d288
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for fail in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 9889d1736e1740ab
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18430
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-9ec03e9cbf88"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-9ec03e9cbf88.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_fail {
    use super::Report;

    #[test]
    fn test_fail_records_message_and_sets_ok_false() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        rep.fail("first failure".to_string());
        assert_eq!(rep.failures.len(), 1);
        assert_eq!(rep.failures[0], "first failure");
        assert!(rep.warnings.is_empty());
        assert_eq!(rep.checked, 0);
        assert!(!rep.ok());
    }

    #[test]
    fn test_fail_handles_empty_string() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        rep.fail("".to_string());
        assert_eq!(rep.failures[0], "");
        assert!(!rep.ok());
    }

    #[test]
    fn test_fail_accumulates_many_messages() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        for i in 0..500 {
            rep.fail(format!("msg {}", i));
        }
        assert_eq!(rep.failures.len(), 500);
        assert_eq!(rep.failures[0], "msg 0");
        assert_eq!(rep.failures[499], "msg 499");
        assert!(!rep.ok());
    }

    #[test]
    fn test_fail_does_not_modify_warnings_or_checked() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: vec![
                "warning one".to_string(),
                "warning two".to_string(),
            ],
            checked: 42,
        };
        rep.fail("error".to_string());
        assert_eq!(
            rep.warnings,
            vec!["warning one".to_string(), "warning two".to_string()]
        );
        assert_eq!(rep.checked, 42);
        assert_eq!(rep.failures, vec!["error".to_string()]);
        assert!(!rep.ok());
    }

    #[test]
    fn test_ok_reflects_failure_state() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        assert!(rep.ok(), "initially ok");
        rep.fail("oops".to_string());
        assert!(!rep.ok(), "after first failure not ok");
        rep.fail("another".to_string());
        assert!(!rep.ok(), "still not ok after second failure");
    }

    #[test]
    fn test_fail_resists_adversarial_large_input() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        // 1 MiB of repetitive data – large enough to stress allocation but still CI‑friendly.
        let big = vec![b'z'; 1_048_576];
        let s = String::from_utf8(big).expect("utf‑8");
        rep.fail(s);
        assert_eq!(rep.failures.len(), 1);
        assert_eq!(rep.failures[0].len(), 1_048_576);
        assert!(!rep.ok());
    }
}
```
