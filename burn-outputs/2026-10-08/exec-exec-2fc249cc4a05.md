# Burn execution exec-2fc249cc4a05

- ts: 2026-10-08T20:35:46Z
- lane: nvidia
- task_id: task-4cb512e2fb7f
- kind: testgen_rs (round 5)
- objective: generate 6 unit tests for fmt in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: aab58008ac1951a3
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15054
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-2fc249cc4a05"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-2fc249cc4a05.txt

## Output excerpt

#[cfg(test)]
mod tests_fmt {
    use super::*;
    use std::fmt::Write;

    #[test]
    fn fmt_io_error() {
        let err = LedgerError::Io("test".into());
        assert_eq!(format!("{}", err), "io: test");
    }

    #[test]
    fn fmt_corrupt_error() {
        let err = LedgerError::Corrupt { line: 42, msg: "something".into() };
        assert_eq!(format!("{}", err), "AUDIT FAIL ledger line 42: something");
    }

    #[test]
    fn fmt_chain_error() {
        let err = LedgerError::Chain { line: 0, msg: "".into() };
        assert_eq!(format!("{}", err), "AUDIT FAIL chain line 0: ");
    }

    #[test]
    fn fmt_io_error_with_newline() {
        let err = LedgerError::Io("line\nnext".into());
        assert_eq!(format!("{}", err), "io: line\nnext");
    }

    #[test]
    fn fmt_corrupt_error_long_message() {
        let msg = "x".repeat(10_000);
        let err = LedgerError::Corrupt { line: 999, msg };
        let formatted = format!("{}", err);
        assert!(formatted.starts_with("AUDIT FAIL ledger line 999: "));
        assert_eq!(formatted.len(), "AUDIT FAIL ledger line 999: ".len() + 10_000);
    }

    #[test]
    fn fmt_adversarial_hostile_formatter() {
        struct PanicWriter;
        impl std::fmt::Write for PanicWriter {
            fn write_str(&mut self, _: &str) -> std::fmt::Result { panic!(); }
        }
        let err = LedgerError::Io("test".into());
        let mut w = PanicWriter;
        let result = std::panic::catch_unwind(|| { let _ = write!(w, "{}", err); });
        assert!(result.is_err());
    }
}
