# Burn execution exec-1aaa08d15a62

- ts: 2026-10-08T20:58:26Z
- lane: nvidia
- task_id: task-4a0d30e544ce
- kind: testgen_rs (round 12)
- objective: generate 6 unit tests for fmt in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 9fe9080ff780b462
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 12020
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-1aaa08d15a62"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-1aaa08d15a62.txt

## Output excerpt

#[cfg(test)]
mod tests_fmt {
    use super::LedgerError;
    use std::fmt;

    #[test]
    fn test_fmt_io() {
        let err = LedgerError::Io("disk full".into());
        assert_eq!(format!("{}", err), "io: disk full");
    }

    #[test]
    fn test_fmt_corrupt() {
        let err = LedgerError::Corrupt { line: 42, msg: "bad".into() };
        assert_eq!(format!("{}", err), "AUDIT FAIL ledger line 42: bad");
    }

    #[test]
    fn test_fmt_chain() {
        let err = LedgerError::Chain { line: 0, msg: "".into() };
        assert_eq!(format!("{}", err), "AUDIT FAIL chain line 0: ");
    }

    #[test]
    fn test_fmt_long_message() {
        let long = "x".repeat(10_000);
        let err = LedgerError::Io(long.clone());
        assert_eq!(format!("{}", err), format!("io: {}", long));
    }

    #[test]
    fn test_fmt_boundary_line_max() {
        let err = LedgerError::Corrupt {
            line: usize::MAX,
            msg: "test".into(),
        };
        assert_eq!(
            format!("{}", err),
            format!("AUDIT FAIL ledger line {}: test", usize::MAX)
        );
    }

    #[test]
    fn test_fmt_propagates_formatter_error() {
        struct BadWriter;
        impl fmt::Write for BadWriter {
            fn write_str(&mut self, _: &str) -> fmt::Result {
                Err(fmt::Error)
            }
        }
        let err = LedgerError::Io("fail".into());
        let mut bw = BadWriter;
        let res = write!(&mut bw, "{}", err);
        assert!(res.is_err());
    }
}
