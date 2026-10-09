# Burn execution exec-605ee1d455fb

- ts: 2026-10-08T20:13:32Z
- lane: nvidia
- task_id: task-c3bf4a16d8de
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for fmt in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 3d3930d86ef1375b
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15180
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-605ee1d455fb"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-605ee1d455fb.txt

## Output excerpt

#[cfg(test)]
mod tests_fmt {
    use super::StoreError;
    use std::fmt;

    #[test]
    fn test_fmt_io_simple() {
        let err = StoreError::Io("hello".to_string());
        assert_eq!(format!("{}", err), "io: hello");
    }

    #[test]
    fn test_fmt_corrupt_boundary() {
        let err = StoreError::Corrupt {
            file: "corrupt.txt".into(),
            line: 0,
            msg: "".into(),
        };
        assert_eq!(format!("{}", err), "AUDIT FAIL corrupt.txt line 0: ");
    }

    #[test]
    fn test_fmt_semantic_empty() {
        let err = StoreError::Semantic("".to_string());
        assert_eq!(format!("{}", err), "semantic: ");
    }

    #[test]
    fn test_fmt_formatter_error_io() {
        struct FailingFormatter;
        impl fmt::Write for FailingFormatter {
            fn write_str(&mut self, _: &str) -> fmt::Result { Err(fmt::Error) }
        }
        let err = StoreError::Io("x".to_string());
        let mut fmt = FailingFormatter;
        let res = write!(&mut fmt, "{}", err);
        assert!(res.is_err());
    }

    #[test]
    fn test_fmt_formatter_error_chain() {
        struct FailingFormatter;
        impl fmt::Write for FailingFormatter {
            fn write_str(&mut self, _: &str) -> fmt::Result { Err(fmt::Error) }
        }
        let err = StoreError::Chain {
            file: "f".into(),
            line: 1,
            msg: "m".into(),
        };
        let mut fmt = FailingFormatter;
        let res = write!(&mut fmt, "{}", err);
        assert!(res.is_err());
    }

    #[test]
    fn test_fmt_adversarial_message_with_braces() {
        let msg = r"{ { } } } {{ }}";
        let err = StoreError::Semantic(msg.to_string());
        let formatted = format!("{}", err);
        assert_eq!(formatted, format!("semantic: {}", msg));
    }
}
