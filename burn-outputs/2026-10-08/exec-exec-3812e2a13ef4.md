# Burn execution exec-3812e2a13ef4

- ts: 2026-10-08T20:29:43Z
- lane: nvidia
- task_id: task-7fe3ee30de68
- kind: testgen_rs (round 3)
- objective: generate 6 unit tests for fmt in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 6a86db5e8331ee1e
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 39192
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-3812e2a13ef4"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-3812e2a13ef4.txt

## Output excerpt

#[cfg(test)]
mod tests_fmt {
    use super::LedgerError;
    use std::fmt::Write;

    #[test]
    fn fmt_io_variant() {
        let err = LedgerError::Io("disk full".to_string());
        let s = format!("{}", err);
        assert_eq!(s, "io: disk full");
    }

    #[test]
    fn fmt_corrupt_variant() {
        let err = LedgerError::Corrupt { line: 42, msg: "bad json".to_string() };
        let s = format!("{}", err);
        assert_eq!(s, "AUDIT FAIL ledger line 42: bad json");
    }

    #[test]
    fn fmt_chain_variant() {
        let err = LedgerError::Chain { line: 7, msg: "hash mismatch".to_string() };
        let s = format!("{}", err);
        assert_eq!(s, "AUDIT FAIL chain line 7: hash mismatch");
    }

    #[test]
    fn fmt_io_empty_message() {
        let err = LedgerError::Io("".to_string());
        let s = format!("{}", err);
        assert_eq!(s, "io: ");
    }

    #[test]
    fn fmt_corrupt_very_long_message() {
        let long = "x".repeat(10_000);
        let err = LedgerError::Corrupt { line: 1, msg: long.clone() };
        let s = format!("{}", err);
        assert_eq!(s, format!("AUDIT FAIL ledger line 1: {}", long));
    }

    #[test]
    fn fmt_adversarial_message_with_braces() {
        let err = LedgerError::Io("{}}{}".to_string());
        let s = format!("{}", err);
        assert_eq!(s, "io: {}}{}");
    }
}
