# Burn execution exec-b7f5b209a4e9

- ts: 2026-10-08T20:49:03Z
- lane: nvidia
- task_id: task-dd35edb88287
- kind: testgen_rs (round 9)
- objective: generate 6 unit tests for fmt in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 91f8f4d9d48dc0dc
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 35755
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-b7f5b209a4e9"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-b7f5b209a4e9.txt

## Output excerpt

#[cfg(test)]
mod tests_fmt {
    use super::*;
    use std::fmt::Write;

    #[test]
    fn fmt_io() {
        let e = LedgerError::Io("disk full".to_string());
        let mut buf = String::new();
        assert_eq!(write!(&mut buf, "{}", e), Ok(()));
        assert_eq!(buf, "io: disk full");
    }

    #[test]
    fn fmt_corrupt() {
        let e = LedgerError::Corrupt { line: 42, msg: "bad json".into() };
        let mut buf = String::new();
        assert_eq!(write!(&mut buf, "{}", e), Ok(()));
        assert_eq!(buf, "AUDIT FAIL ledger line 42: bad json");
    }

    #[test]
    fn fmt_chain() {
        let e = LedgerError::Chain { line: 0, msg: "".into() };
        let mut buf = String::new();
        assert_eq!(write!(&mut buf, "{}", e), Ok(()));
        assert_eq!(buf, "AUDIT FAIL chain line 0: ");
    }

    #[test]
    fn fmt_io_empty_message() {
        let e = LedgerError::Io("".into());
        let mut buf = String::new();
        assert_eq!(write!(&mut buf, "{}", e), Ok(()));
        assert_eq!(buf, "io: ");
    }

    #[test]
    fn fmt_corrupt_large_line() {
        let e = LedgerError::Corrupt {
            line: usize::MAX,
            msg: "x".repeat(1000).into(),
        };
        let mut buf = String::new();
        assert_eq!(write!(&mut buf, "{}", e), Ok(()));
        assert!(buf.starts_with("AUDIT FAIL ledger line "));
        assert!(buf.ends_with(&"x".repeat(1000)));
    }

    #[test]
    fn fmt_adversarial_hostile_formatter() {
        struct BadWrite;
        impl Write for BadWrite {
            fn write_str(&mut self, _: &str) -> Result<(), std::fmt::Error> {
                Err(std::fmt::Error)
            }
        }
        let e = LedgerError::Io("test".into());
        let mut bw = BadWrite;
        assert_eq!(write!(&mut bw, "{}", e), Err(std::fmt::Error));
    }
}
