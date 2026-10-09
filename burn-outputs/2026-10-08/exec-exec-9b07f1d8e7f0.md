# Burn execution exec-9b07f1d8e7f0

- ts: 2026-10-08T20:45:28Z
- lane: nvidia
- task_id: task-321d61ebaeb2
- kind: testgen_rs (round 8)
- objective: generate 6 unit tests for fmt in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 3a693b1ffd58ea13
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 13919
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-9b07f1d8e7f0"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-9b07f1d8e7f0.txt

## Output excerpt

#[cfg(test)]
mod tests_fmt {
    use super::LedgerError;

    #[test]
    fn fmt_io_normal() {
        let err = LedgerError::Io("test error".to_string());
        let s = format!("{}", err);
        assert_eq!(s, "io: test error");
    }

    #[test]
    fn fmt_corrupt_boundary() {
        let err = LedgerError::Corrupt { line: 0, msg: "".to_string() };
        let s = format!("{}", err);
        assert_eq!(s, "AUDIT FAIL ledger line 0: ");
    }

    #[test]
    fn fmt_chain_normal() {
        let err = LedgerError::Chain { line: 42, msg: "something went wrong".to_string() };
        let s = format!("{}", err);
        assert_eq!(s, "AUDIT FAIL chain line 42: something went wrong");
    }

    #[test]
    fn fmt_io_error_path_newline() {
        let err = LedgerError::Io("line\nwith\nnewlines".to_string());
        let s = format!("{}", err);
        assert_eq!(s, "io: line\nwith\nnewlines");
    }

    #[test]
    fn fmt_corrupt_error_path_quotes() {
        let err = LedgerError::Corrupt {
            line: 7,
            msg: r#"He said "hi""#.to_string(),
        };
        let s = format!("{}", err);
        assert_eq!(s, r#"AUDIT FAIL ledger line 7: He said "hi""#);
    }

    #[test]
    fn fmt_adversarial_huge() {
        let big = "x".repeat(10_000);
        let err = LedgerError::Io(big.clone());
        let s = format!("{}", err);
        assert_eq!(s, format!("io: {}", big));
    }
}
