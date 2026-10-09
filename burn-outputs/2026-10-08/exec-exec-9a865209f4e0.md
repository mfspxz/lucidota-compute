# Burn execution exec-9a865209f4e0

- ts: 2026-10-08T21:05:02Z
- lane: nvidia
- task_id: task-8f6e106b6641
- kind: testgen_rs (round 14)
- objective: generate 6 unit tests for fmt in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: d1639fd30f40edb2
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 12807
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-9a865209f4e0"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-9a865209f4e0.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_fmt {
    use super::LedgerError;
    use std::fmt::Write;

    #[test]
    fn test_fmt_io_basic() {
        let err = LedgerError::Io("disk full".into());
        assert_eq!(format!("{}", err), "io: disk full");
    }

    #[test]
    fn test_fmt_corrupt_basic() {
        let err = LedgerError::Corrupt {
            line: 42,
            msg: "bad".into(),
        };
        assert_eq!(format!("{}", err), "AUDIT FAIL ledger line 42: bad");
    }

    #[test]
    fn test_fmt_chain_basic() {
        let err = LedgerError::Chain {
            line: 7,
            msg: "link broken".into(),
        };
        assert_eq!(format!("{}", err), "AUDIT FAIL chain line 7: link broken");
    }

    #[test]
    fn test_fmt_io_unicode() {
        let err = LedgerError::Io("🚀".into());
        assert_eq!(format!("{}", err), "io: 🚀");
    }

    #[test]
    fn test_fmt_corrupt_newline_msg() {
        let err = LedgerError::Corrupt {
            line: 3,
            msg: "line\nwith\nnewlines".into(),
        };
        assert_eq!(
            format!("{}", err),
            "AUDIT FAIL ledger line 3: line\nwith\nnewlines"
        );
    }

    #[test]
    fn test_fmt_adversarial_formatter_fails() {
        struct BrokenWriter;
        impl Write for BrokenWriter {
            fn write_str(&mut self, _: &str) -> Result<(), std::fmt::Error> {
                Err(std::fmt::Error)
            }
        }

        let err = LedgerError::Io("test".into());
        let mut bw = BrokenWriter;
        let res = err.fmt(&mut bw);
        assert!(res.is_err());
    }
}
```
