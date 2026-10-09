# Burn execution exec-53dbc6e57223

- ts: 2026-10-08T21:14:56Z
- lane: nvidia
- task_id: task-f4bd8f1cfa81
- kind: testgen_rs (round 17)
- objective: generate 6 unit tests for fmt in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: a84842329d8477d3
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=no, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19863
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-53dbc6e57223"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-53dbc6e57223.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_fmt {
    use super::LedgerError;

    #[test]
    fn fmt_io_empty_message() {
        let err = LedgerError::Io(String::new());
        let s = format!("{}", err);
        assert_eq!(s, "io: ");
    }

    #[test]
    fn fmt_corrupt_line_one() {
        let err = LedgerError::Corrupt { line: 1, msg: "bad".into() };
        let s = format!("{}", err);
        assert_eq!(s, "AUDIT FAIL ledger line 1: bad");
    }

    #[test]
    fn fmt_chain_large_line() {
        let err = LedgerError::Chain {
            line: usize::MAX,
            msg: "x".into(),
        };
        let s = format!("{}", err);
        assert_eq!(s, format!("AUDIT FAIL chain line {}: x", usize::MAX));
    }

    #[test]
    fn fmt_io_special_chars() {
        let err = LedgerError::Io("{} {} \\n".into());
        let s = format!("{}", err);
        assert_eq!(s, "io: {} {} \\n");
    }

    #[test]
    fn fmt_corrupt_msg_with_braces() {
        let err = LedgerError::Corrupt {
            line: 42,
            msg: "value {0}".into(),
        };
        let s = format!("{}", err);
        assert_eq!(s, "AUDIT FAIL ledger line 42: value {0}");
    }

    #[test]
    fn fmt_adversarial_long_message() {
        let long = "a".repeat(10_000);
        let err = LedgerError::Io(long.clone());
        let s = format!("{}", err);
        assert_eq!(s, format!("io: {}", long));
    }
}
```

**Hardening pass – deterministic CI checks**

1. `fmt_io_empty_message` – CI runs `cargo test tests_fmt::fmt_io_empty_message` and verifies the output equals `"io: "`.
2. `fmt_corrupt_line_one` – CI runs the test and checks exact string `"AUDIT FAIL ledger line 1: bad"`.
3. `fmt_chain_large_line` – CI runs the test and validates the formatted line number equals `usize::MAX`.
4. `fmt_io_special_chars` – CI runs the test and ensures special characters (`{}`, `\\n`) are emitted literally.
5. `fmt_corrupt_msg_with_braces` – CI runs the test and confirms braces in the message are not interpreted as format specifiers.
6. `fmt_adversarial_long_message` – CI runs the test and asserts the output length matches `4 + len(long)` (prefix `"io: "` plus the 10 000‑`a` string). Each check is a simple equality assertion that can be executed deterministically in CI.
