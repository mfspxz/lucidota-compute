# Burn execution exec-496fc63e7565

- ts: 2026-10-08T21:11:48Z
- lane: nvidia
- task_id: task-10b6a03390dc
- kind: testgen_rs (round 16)
- objective: generate 6 unit tests for fmt in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 31fbcd28ee632d99
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 25404
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-496fc63e7565"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-496fc63e7565.txt

## Output excerpt

#[cfg(test)]
mod tests_fmt {
    use super::LedgerError;
    use std::fmt::Write;

    #[test]
    fn fmt_io_variant() {
        let err = LedgerError::Io("test io".to_string());
        let mut s = String::new();
        write!(&mut s, "{}", err).expect("fmt should not fail");
        assert_eq!(s, "io: test io");
    }

    #[test]
    fn fmt_corrupt_variant() {
        let err = LedgerError::Corrupt {
            line: 7,
            msg: "corrupt".to_string(),
        };
        let mut s = String::new();
        write!(&mut s, "{}", err).expect("fmt should not fail");
        assert_eq!(s, "AUDIT FAIL ledger line 7: corrupt");
    }

    #[test]
    fn fmt_chain_variant() {
        let err = LedgerError::Chain {
            line: 13,
            msg: "chain".to_string(),
        };
        let mut s = String::new();
        write!(&mut s, "{}", err).expect("fmt should not fail");
        assert_eq!(s, "AUDIT FAIL chain line 13: chain");
    }

    #[test]
    fn fmt_io_formatter_error() {
        struct BadFmt;
        impl Write for BadFmt {
            fn write_str(&mut self, _: &str) -> std::fmt::Result {
                Err(std::fmt::Error)
            }
        }
        let err = LedgerError::Io("x".to_string());
        let mut bf = BadFmt;
        let res = std::fmt::write(&mut bf, format_args!("{}", err));
        assert!(res.is_err());
    }

    #[test]
    fn fmt_corrupt_formatter_error() {
        struct BadFmt;
        impl Write for BadFmt {
            fn write_str(&mut self, _: &str) -> std::fmt::Result {
                Err(std::fmt::Error)
            }
        }
        let err = LedgerError::Corrupt {
            line: 0,
            msg: "y".to_string(),
        };
        let mut bf = BadFmt;
        let res = std::fmt::write(&mut bf, format_args!("{}", err));
        assert!(res.is_err());
    }

    #[test]
    fn fmt_adversarial_unicode_and_control() {
        // Includes null byte, newline, emoji, and other Unicode.
        let msg = "line\u{0000}with\nnull and \u{1F600} smiley";
        let err = LedgerError::Io(msg.to_string());
        let mut s = String::new();
        write!(&mut s, "{}", err).expect("fmt should not fail");
        assert_eq!(s, format!("io: {}", msg));
    }
}
