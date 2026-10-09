# Burn execution exec-26e7ab029198

- ts: 2026-10-08T20:32:48Z
- lane: nvidia
- task_id: task-54614e0f35db
- kind: testgen_rs (round 4)
- objective: generate 6 unit tests for fmt in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: a019a894758a22ae
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 29914
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-26e7ab029198"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-26e7ab029198.txt

## Output excerpt

#[cfg(test)]
mod tests_fmt {
    use crate::LedgerError;
    use std::fmt::Write;

    #[test]
    fn fmt_io_happy() {
        let err = LedgerError::Io("msg".into());
        let mut buf = String::new();
        err.fmt(&mut std::fmt::Formatter::new(&mut buf)).unwrap();
        assert_eq!(buf, "io: msg");
    }

    #[test]
    fn fmt_corrupt_happy() {
        let err = LedgerError::Corrupt {
            line: 42,
            msg: "bad".into(),
        };
        let mut buf = String::new();
        err.fmt(&mut std::fmt::Formatter::new(&mut buf)).unwrap();
        assert_eq!(buf, "AUDIT FAIL ledger line 42: bad");
    }

    #[test]
    fn fmt_chain_happy() {
        let err = LedgerError::Chain {
            line: 999,
            msg: "oops".into(),
        };
        let mut buf = String::new();
        err.fmt(&mut std::fmt::Formatter::new(&mut buf)).unwrap();
        assert_eq!(buf, "AUDIT FAIL chain line 999: oops");
    }

    #[test]
    fn fmt_io_boundary_empty_msg() {
        let err = LedgerError::Io("".into());
        let mut buf = String::new();
        err.fmt(&mut std::fmt::Formatter::new(&mut buf)).unwrap();
        assert_eq!(buf, "io: ");
    }

    #[test]
    fn fmt_corrupt_boundary_max_line() {
        let err = LedgerError::Corrupt {
            line: usize::MAX,
            msg: "x".into(),
        };
        let mut buf = String::new();
        err.fmt(&mut std::fmt::Formatter::new(&mut buf)).unwrap();
        assert_eq!(buf, &format!("AUDIT FAIL ledger line {}: x", usize::MAX));
    }

    #[test]
    fn fmt_propagates_write_error() {
        struct FailWrite;
        impl Write for FailWrite {
            fn write_str(&mut self, _: &str) -> std::fmt::Result {
                Err(std::fmt::Error)
            }
        }
        let err = LedgerError::Io("test".into());
        let mut fw = FailWrite;
        let res = err.fmt(&mut std::fmt::Formatter::new(&mut fw));
        assert!(res.is_err());
    }

    #[test]
    fn fmt_adversarial_long_message() {
        let long = "a".repeat(10_000);
        let err = LedgerError::Io(long.clone());
        let mut buf = String::new();
        err.fmt(&mut std::fmt::Formatter::new(&mut buf)).unwrap();
        assert_eq!(buf, format!("io: {}", long));
    }
}
