# Burn execution exec-6dc98d733c63

- ts: 2026-10-08T21:06:48Z
- lane: nvidia
- task_id: task-2b49c42cff93
- kind: testgen_rs (round 14)
- objective: generate 6 unit tests for fmt in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 1d69dc97666e2e1c
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21394
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-6dc98d733c63"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-6dc98d733c63.txt

## Output excerpt

#[cfg(test)]
mod tests_fmt {
    use super::*;
    use std::fmt;

    #[test]
    fn fmt_io_empty_message() {
        let err = StoreError::Io("".to_string());
        assert_eq!(format!("{}", err), "io: ");
    }

    #[test]
    fn fmt_corrupt_boundary() {
        let err = StoreError::Corrupt {
            file: "".to_string(),
            line: 1,
            msg: "".to_string(),
        };
        assert_eq!(format!("{}", err), "AUDIT FAIL  line 1: ");
    }

    #[test]
    fn fmt_chain_long_line() {
        let err = StoreError::Chain {
            file: "very_long_file_name_that_might_be_used_in_a_boundary_check.txt".to_string(),
            line: 99_999,
            msg: "x".repeat(10_000),
        };
        let got = format!("{}", err);
        assert_eq!(
            got,
            format!(
                "AUDIT FAIL very_long_file_name_that_might_be_used_in_a_boundary_check.txt chain line 99999: {}",
                "x".repeat(10_000)
            )
        );
    }

    #[test]
    fn fmt_error_path_io_write_fails() {
        struct FailWriter;
        impl fmt::Write for FailWriter {
            fn write_str(&mut self, _: &str) -> fmt::Result { Err(fmt::Error) }
        }
        let err = StoreError::Io("fail".to_string());
        let mut w = FailWriter;
        let res = fmt::write(&mut w, format_args!("{}", err));
        assert!(res.is_err());
    }

    #[test]
    fn fmt_error_path_corrupt_write_fails() {
        struct FailWriter;
        impl fmt::Write for FailWriter {
            fn write_str(&mut self, _: &str) -> fmt::Result { Err(fmt::Error) }
        }
        let err = StoreError::Corrupt {
            file: "f".into(),
            line: 2,
            msg: "m".into(),
        };
        let mut w = FailWriter;
        let res = fmt::write(&mut w, format_args!("{}", err));
        assert!(res.is_err());
    }

    #[test]
    fn fmt_adversarial_hostile_input() {
        let err = StoreError::Corrupt {
            // Contains newline, colon, braces, and percent to stress formatting
            file: "bad\n{}:%".to_string(),
            line: 0,
            msg: "{} {}".to_string(),
        };
        let got = format!("{}", err);
        assert_eq!(
            got,
            format!(
                "AUDIT FAIL bad\n{{}}:%: line 0: {{}} {{}}"
            )
        );
    }
}
