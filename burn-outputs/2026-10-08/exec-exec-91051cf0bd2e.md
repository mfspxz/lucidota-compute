# Burn execution exec-91051cf0bd2e

- ts: 2026-10-08T20:39:05Z
- lane: nvidia
- task_id: task-70a4431bd8cf
- kind: testgen_rs (round 6)
- objective: generate 6 unit tests for fmt in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 7a199e12369d549a
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19694
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-91051cf0bd2e"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-91051cf0bd2e.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_fmt {
    use super::*;
    use std::fmt;

    #[test]
    fn fmt_io_empty_message() {
        let e = LedgerError::Io(String::new());
        let s = format!("{}", e);
        assert_eq!(s, "io: ");
    }

    #[test]
    fn fmt_io_long_message() {
        let msg = "x".repeat(10_000);
        let e = LedgerError::Io(msg.clone());
        let s = format!("{}", e);
        assert_eq!(s, format!("io: {}", msg));
    }

    #[test]
    fn fmt_corrupt_boundary_line() {
        let e0 = LedgerError::Corrupt { line: 0, msg: "test".into() };
        assert_eq!(format!("{}", e0), "AUDIT FAIL ledger line 0: test");
        let emax = LedgerError::Corrupt { line: usize::MAX, msg: "test".into() };
        assert_eq!(format!("{}", emax), format!("AUDIT FAIL ledger line {}: test", usize::MAX));
    }

    #[test]
    fn fmt_chain_formatting() {
        let e = LedgerError::Chain { line: 42, msg: "something".into() };
        assert_eq!(format!("{}", e), "AUDIT FAIL chain line 42: something");
    }

    #[test]
    fn fmt_error_propagation() {
        struct BrokenFormatter;
        impl fmt::Write for BrokenFormatter {
            fn write_str(&mut self, _: &str) -> fmt::Result {
                Err(fmt::Error)
            }
        }
        let mut f = BrokenFormatter;
        let e = LedgerError::Io("oops".into());
        let res = e.fmt(&mut f);
        assert!(res.is_err());
    }

    #[test]
    fn fmt_adversarial_hostile_caller() {
        struct PanickingFormatter;
        impl fmt::Write for PanickingFormatter {
            fn write_str(&mut self, _: &str) -> fmt::Result {
                panic!("hostile write");
            }
        }
        let mut f = PanickingFormatter;
        let e = LedgerError::Corrupt { line: 1, msg: "bad".into() };
        let res = std::panic::catch_unwind(|| e.fmt(&mut f));
        assert!(res.is_err());
    }
}
```
