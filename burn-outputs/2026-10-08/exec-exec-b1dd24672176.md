# Burn execution exec-b1dd24672176

- ts: 2026-10-08T20:15:09Z
- lane: nvidia
- task_id: task-5b81ce0daa3c
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for fmt in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 915c9fdda1bc354c
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 11605
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-b1dd24672176"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-b1dd24672176.txt

## Output excerpt

#[cfg(test)]
mod tests_fmt {
    use super::LedgerError;

    #[test]
    fn fmt_io_variant() {
        let err = LedgerError::Io("failed to open".into());
        let s = format!("{}", err);
        assert_eq!(s, "io: failed to open");
    }

    #[test]
    fn fmt_corrupt_variant() {
        let err = LedgerError::Corrupt { line: 42, msg: "bad json".into() };
        let s = format!("{}", err);
        assert_eq!(s, "AUDIT FAIL ledger line 42: bad json");
    }

    #[test]
    fn fmt_chain_variant_boundary() {
        let err = LedgerError::Chain { line: 0, msg: "".into() };
        let s = format!("{}", err);
        assert_eq!(s, "AUDIT FAIL chain line 0: ");
    }

    #[test]
    fn fmt_io_with_empty_message() {
        let err = LedgerError::Io("".into());
        let s = format!("{}", err);
        assert_eq!(s, "io: ");
    }

    #[test]
    fn fmt_corrupt_with_newline_in_msg() {
        let err = LedgerError::Corrupt { line: 5, msg: "line\nwith\nnewline".into() };
        let s = format!("{}", err);
        assert_eq!(s, "AUDIT FAIL ledger line 5: line\nwith\nnewline");
    }

    #[test]
    fn fmt_adversarial_huge_inputs() {
        let huge_line: usize = usize::MAX;
        let huge_msg = "x".repeat(10_000);
        let err = LedgerError::Corrupt { line: huge_line, msg: huge_msg.clone() };
        let s = format!("{}", err);
        let expected_prefix = format!("AUDIT FAIL ledger line {}: ", huge_line);
        assert!(s.starts_with(&expected_prefix));
        assert_eq!(&s[expected_prefix.len()..], huge_msg);
    }
}
