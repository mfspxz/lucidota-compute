# Burn execution exec-0da787a8dff2

- ts: 2026-10-08T20:42:15Z
- lane: nvidia
- task_id: task-71aca6afbe55
- kind: testgen_rs (round 7)
- objective: generate 6 unit tests for fmt in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 383b4f7b3a9b12aa
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15100
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-0da787a8dff2"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-0da787a8dff2.txt

## Output excerpt

#[cfg(test)]
mod tests_fmt {
    use super::LedgerError;

    #[test]
    fn fmt_io_variant() {
        let err = LedgerError::Io("test".into());
        assert_eq!(format!("{}", err), "io: test");
    }

    #[test]
    fn fmt_corrupt_variant() {
        let err = LedgerError::Corrupt { line: 42, msg: "something".into() };
        assert_eq!(format!("{}", err), "AUDIT FAIL ledger line 42: something");
    }

    #[test]
    fn fmt_chain_variant() {
        let err = LedgerError::Chain { line: 0, msg: "zero".into() };
        assert_eq!(format!("{}", err), "AUDIT FAIL chain line 0: zero");
    }

    #[test]
    fn fmt_io_empty_message() {
        let err = LedgerError::Io("".into());
        assert_eq!(format!("{}", err), "io: ");
    }

    #[test]
    fn fmt_corrupt_large_line() {
        let err = LedgerError::Corrupt { line: usize::MAX, msg: "x".into() };
        let s = format!("{}", err);
        assert!(s.contains("AUDIT FAIL ledger line"));
        assert!(s.contains(&usize::MAX.to_string()));
    }

    #[test]
    fn fmt_adversarial_formatter_flags() {
        let err = LedgerError::Corrupt { line: 5, msg: "{}".into() };
        let s = format!("{:>20}", err);
        let expected = format!("{:>20}", "AUDIT FAIL ledger line 5: {}");
        assert_eq!(s, expected);
    }
}
