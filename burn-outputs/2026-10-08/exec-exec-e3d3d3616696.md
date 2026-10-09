# Burn execution exec-e3d3d3616696

- ts: 2026-10-08T21:07:42Z
- lane: nvidia
- task_id: task-1a078e3725f7
- kind: testgen_rs (round 15)
- objective: generate 6 unit tests for warn in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 0fafa32159120f34
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18081
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-e3d3d3616696"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-e3d3d3616696.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_warn {
    use super::Report;

    #[test]
    fn warn_empty_message() {
        let mut rep = Report {
            warnings: Vec::new(),
            failures: Vec::new(),
            checked: 0,
        };
        rep.warn(String::new());
        assert_eq!(rep.warnings.len(), 1);
        assert_eq!(rep.warnings[0], "");
        assert!(rep.ok());
    }

    #[test]
    fn warn_single_message() {
        let mut rep = Report {
            warnings: Vec::new(),
            failures: Vec::new(),
            checked: 0,
        };
        rep.warn("first warning".to_string());
        assert_eq!(rep.warnings.len(), 1);
        assert_eq!(rep.warnings[0], "first warning");
        assert!(rep.ok());
    }

    #[test]
    fn warn_boundary_large_message() {
        let mut rep = Report {
            warnings: Vec::new(),
            failures: Vec::new(),
            checked: 0,
        };
        let big = "x".repeat(10_000);
        rep.warn(big.clone());
        assert_eq!(rep.warnings.len(), 1);
        assert_eq!(rep.warnings[0], big);
        assert!(rep.ok());
    }

    #[test]
    fn warn_does_not_affect_failures() {
        let mut rep = Report {
            warnings: Vec::new(),
            failures: Vec::new(),
            checked: 0,
        };
        rep.warn("warning".to_string());
        rep.fail("failure".to_string());
        assert_eq!(rep.warnings.len(), 1);
        assert_eq!(rep.failures.len(), 1);
        assert!(!rep.ok());
    }

    #[test]
    fn warn_multiple_calls() {
        let mut rep = Report {
            warnings: Vec::new(),
            failures: Vec::new(),
            checked: 0,
        };
        rep.warn("a".to_string());
        rep.warn("b".to_string());
        rep.warn("c".to_string());
        assert_eq!(rep.warnings.len(), 3);
        assert_eq!(rep.warnings[0], "a");
        assert_eq!(rep.warnings[1], "b");
        assert_eq!(rep.warnings[2], "c");
        assert!(rep.ok());
    }

    #[test]
    fn warn_adversarial_long_and_many() {
        let mut rep = Report {
            warnings: Vec::new(),
            failures: Vec::new(),
            checked: 0,
        };
        for i in 0..1000 {
            let msg = format!("warning-{:04}", i);
            rep.warn(msg);
        }
        assert_eq!(rep.warnings.len(), 1000);
        assert_eq!(rep.warnings[0], "warning-0000");
        assert_eq!(rep.warnings[999], "warning-0999");
        assert!(rep.ok());
    }
}
```
