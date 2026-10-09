# Burn execution exec-4dd05533ec4d

- ts: 2026-10-08T21:08:18Z
- lane: nvidia
- task_id: task-2566a3aa9385
- kind: testgen_rs (round 15)
- objective: generate 6 unit tests for fmt in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 50754e2c8b80cdda
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 11703
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-4dd05533ec4d"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-4dd05533ec4d.txt

## Output excerpt

#[cfg(test)]
mod tests_fmt {
    use super::LedgerError;
    use std::fmt::Write;

    #[test]
    fn fmt_io_happy() {
        let err = LedgerError::Io("file not found".to_string());
        let mut s = String::new();
        write!(&mut s, "{}", err).unwrap();
        assert_eq!(s, "io: file not found");
    }

    #[test]
    fn fmt_io_empty_msg() {
        let err = LedgerError::Io("".to_string());
        let mut s = String::new();
        write!(&mut s, "{}", err).unwrap();
        assert_eq!(s, "io: ");
    }

    #[test]
    fn fmt_corrupt_happy() {
        let err = LedgerError::Corrupt {
            line: 42,
            msg: "bad json".to_string(),
        };
        let mut s = String::new();
        write!(&mut s, "{}", err).unwrap();
        assert_eq!(s, "AUDIT FAIL ledger line 42: bad json");
    }

    #[test]
    fn fmt_corrupt_line_zero() {
        let err = LedgerError::Corrupt {
            line: 0,
            msg: "utf8".to_string(),
        };
        let mut s = String::new();
        write!(&mut s, "{}", err).unwrap();
        assert_eq!(s, "AUDIT FAIL ledger line 0: utf8");
    }

    #[test]
    fn fmt_chain_happy() {
        let err = LedgerError::Chain {
            line: 99,
            msg: "hash mismatch".to_string(),
        };
        let mut s = String::new();
        write!(&mut s, "{}", err).unwrap();
        assert_eq!(s, "AUDIT FAIL chain line 99: hash mismatch");
    }

    #[test]
    fn fmt_adversarial_long_message() {
        let long = "x".repeat(10_000);
        let err = LedgerError::Io(long.clone());
        let mut s = String::new();
        write!(&mut s, "{}", err).unwrap();
        assert_eq!(s, format!("io: {}", long));
    }
}
