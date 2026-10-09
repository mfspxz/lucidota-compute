# Burn execution exec-eb00b0750708

- ts: 2026-10-08T20:19:34Z
- lane: nvidia
- task_id: task-6103a0a6ac64
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for fmt in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 0ab5c0114e418a6f
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 10254
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-eb00b0750708"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-eb00b0750708.txt

## Output excerpt

#[cfg(test)]
mod tests_fmt {
    use super::*;
    use std::fmt::Write;

    #[test]
    fn fmt_io_happy() {
        let err = LedgerError::Io("disk full".into());
        let mut buf = String::new();
        write!(&mut buf, "{}", err).expect("fmt should not fail");
        assert_eq!(buf, "io: disk full");
    }

    #[test]
    fn fmt_corrupt_happy() {
        let err = LedgerError::Corrupt {
            line: 42,
            msg: "missing field".into(),
        };
        let mut buf = String::new();
        write!(&mut buf, "{}", err).expect("fmt should not fail");
        assert_eq!(buf, "AUDIT FAIL ledger line 42: missing field");
    }

    #[test]
    fn fmt_chain_happy() {
        let err = LedgerError::Chain {
            line: 7,
            msg: "hash mismatch".into(),
        };
        let mut buf = String::new();
        write!(&mut buf, "{}", err).expect("fmt should not fail");
        assert_eq!(buf, "AUDIT FAIL chain line 7: hash mismatch");
    }

    #[test]
    fn fmt_io_boundary_empty_msg() {
        let err = LedgerError::Io("".into());
        let mut buf = String::new();
        write!(&mut buf, "{}", err).expect("fmt should not fail");
        assert_eq!(buf, "io: ");
    }

    #[test]
    fn fmt_corrupt_boundary_large_line() {
        let err = LedgerError::Corrupt {
            line: usize::MAX as u64,
            msg: "x".repeat(10_000).into(),
        };
        let mut buf = String::new();
        write!(&mut buf, "{}", err).expect("fmt should not fail");
        assert!(buf.starts_with("AUDIT FAIL ledger line "));
        assert!(buf.ends_with(&"x".repeat(10_000)));
    }

    #[test]
    fn fmt_adversarial_bad_writer() {
        struct BadWriter;
        impl Write for BadWriter {
            fn write_str(&mut self, _: &str) -> Result<(), std::fmt::Error> {
                Err(std::fmt::Error)
            }
        }
        let err = LedgerError::Io("test".into());
        let mut bw = BadWriter;
        let res = write!(&mut bw, "{}", err);
        assert!(res.is_err());
    }
}
