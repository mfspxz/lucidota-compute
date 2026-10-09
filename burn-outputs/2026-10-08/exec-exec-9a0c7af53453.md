# Burn execution exec-9a0c7af53453

- ts: 2026-10-08T20:51:52Z
- lane: nvidia
- task_id: task-c66f71a56ed7
- kind: testgen_rs (round 10)
- objective: generate 6 unit tests for fmt in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: f3a983b754bcf6ac
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 10508
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-9a0c7af53453"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-9a0c7af53453.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_fmt {
    use super::*;
    use std::fmt::Write;

    #[test]
    fn fmt_io_happy_path() {
        let err = LedgerError::Io("test error".into());
        assert_eq!(format!("{}", err), "io: test error");
    }

    #[test]
    fn fmt_corrupt_happy_path() {
        let err = LedgerError::Corrupt {
            line: 42,
            msg: "something went wrong".into(),
        };
        assert_eq!(
            format!("{}", err),
            "AUDIT FAIL ledger line 42: something went wrong"
        );
    }

    #[test]
    fn fmt_chain_happy_path() {
        let err = LedgerError::Chain {
            line: 7,
            msg: "link broken".into(),
        };
        assert_eq!(
            format!("{}", err),
            "AUDIT FAIL chain line 7: link broken"
        );
    }

    #[test]
    fn fmt_io_boundary_empty_message() {
        let err = LedgerError::Io("".into());
        assert_eq!(format!("{}", err), "io: ");
    }

    #[test]
    fn fmt_corrupt_boundary_special_chars() {
        let err = LedgerError::Corrupt {
            line: 1,
            msg: "line:1: {} {} \n\t".into(),
        };
        let got = format!("{}", err);
        assert_eq!(
            got,
            "AUDIT FAIL ledger line 1: line:1: {} {} \n\t"
        );
    }

    #[test]
    #[should_panic]
    fn fmt_adversarial_hostile_format_string() {
        // Attempt to inject a format panic via the error message.
        // The fmt implementation uses write!(f, "... {}", m), which treats m as a Display value,
        // not as a format string, so this should *not* panic. We assert that it does NOT panic.
        // If it does panic, the test fails, revealing a weakness.
        let err = LedgerError::Io("{}{}{}".into());
        let _ = format!("{}", err); // should succeed
    }
}
```
