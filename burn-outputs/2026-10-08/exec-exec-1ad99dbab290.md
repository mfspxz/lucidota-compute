# Burn execution exec-1ad99dbab290

- ts: 2026-10-08T21:01:43Z
- lane: nvidia
- task_id: task-00cefc974465
- kind: testgen_rs (round 13)
- objective: generate 6 unit tests for fmt in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 063fc340e19e1ec3
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 13560
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-1ad99dbab290"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-1ad99dbab290.txt

## Output excerpt

#[cfg(test)]
mod tests_fmt {
    use super::LedgerError;
    use std::fmt;

    #[test]
    fn fmt_io() {
        let e = LedgerError::Io("disk full".into());
        assert_eq!(format!("{}", e), "io: disk full");
    }

    #[test]
    fn fmt_corrupt() {
        let e = LedgerError::Corrupt {
            line: 42,
            msg: "bad checksum".into(),
        };
        assert_eq!(format!("{}", e), "AUDIT FAIL ledger line 42: bad checksum");
    }

    #[test]
    fn fmt_chain() {
        let e = LedgerError::Chain {
            line: 0,
            msg: "link mismatch".into(),
        };
        assert_eq!(format!("{}", e), "AUDIT FAIL chain line 0: link mismatch");
    }

    #[test]
    fn fmt_corrupt_empty_msg() {
        let e = LedgerError::Corrupt {
            line: 1,
            msg: "".into(),
        };
        assert_eq!(format!("{}", e), "AUDIT FAIL ledger line 1: ");
    }

    #[test]
    fn fmt_chain_line_zero() {
        let e = LedgerError::Chain {
            line: 0,
            msg: "zero".into(),
        };
        assert_eq!(format!("{}", e), "AUDIT FAIL chain line 0: zero");
    }

    #[test]
    fn fmt_adversarial_hostile_formatter() {
        struct BrokenWriter;
        impl fmt::Write for BrokenWriter {
            fn write_str(&mut self, _: &str) -> fmt::Result {
                Err(fmt::Error)
            }
        }
        let e = LedgerError::Io("test".into());
        let mut bw = BrokenWriter;
        let res = fmt::write(&mut bw, format_args!("{}", e));
        assert!(res.is_err());
    }
}
