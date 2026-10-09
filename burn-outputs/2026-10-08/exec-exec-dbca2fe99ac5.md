# Burn execution exec-dbca2fe99ac5

- ts: 2026-10-08T20:26:04Z
- lane: nvidia
- task_id: task-3377d06ff991
- kind: testgen_rs (round 2)
- objective: generate 6 unit tests for fmt in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 9dab90898a1986c7
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 13171
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-dbca2fe99ac5"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-dbca2fe99ac5.txt

## Output excerpt

#[cfg(test)]
mod tests_fmt {
    use super::*;
    use std::fmt::Write;

    #[test]
    fn fmt_io() {
        let err = LedgerError::Io("disk full".into());
        assert_eq!(format!("{}", err), "io: disk full");
        let mut s = String::new();
        write!(&mut s, "{}", err).unwrap();
        assert_eq!(s, "io: disk full");
    }

    #[test]
    fn fmt_corrupt() {
        let err = LedgerError::Corrupt { line: 42, msg: "bad json".into() };
        assert_eq!(format!("{}", err), "AUDIT FAIL ledger line 42: bad json");
    }

    #[test]
    fn fmt_chain() {
        let err = LedgerError::Chain { line: 0, msg: "link broken".into() };
        assert_eq!(format!("{}", err), "AUDIT FAIL chain line 0: link broken");
    }

    #[test]
    fn fmt_io_empty_message() {
        let err = LedgerError::Io("".into());
        assert_eq!(format!("{}", err), "io: ");
    }

    #[test]
    fn fmt_corrupt_max_line() {
        let err = LedgerError::Corrupt {
            line: usize::MAX,
            msg: "x".into(),
        };
        let s = format!("{}", err);
        assert!(s.contains("AUDIT FAIL ledger line") && s.contains(&usize::MAX.to_string()));
    }

    #[test]
    fn fmt_propagates_write_error() {
        struct BrokenWriter;
        impl std::fmt::Write for BrokenWriter {
            fn write_str(&mut self, _: &str) -> std::fmt::Result {
                Err(std::fmt::Error)
            }
        }
        let err = LedgerError::Io("test".into());
        let mut bw = BrokenWriter;
        let res = std::fmt::Write::write_fmt(&mut bw, format_args!("{}", err));
        assert!(res.is_err());
    }
}
