# Burn execution exec-ecfc443f19b0

- ts: 2026-10-08T20:07:34Z
- lane: nvidia
- task_id: task-a0da24263814
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for fmt in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 849b734f631f38e7
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 7447
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-ecfc443f19b0"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-ecfc443f19b0.txt

## Output excerpt

#[cfg(test)]
mod tests_fmt {
    use super::*;
    use std::fmt::Write;

    #[test]
    fn fmt_io() {
        let err = LedgerError::Io("some io error".to_string());
        assert_eq!(format!("{}", err), "io: some io error");
    }

    #[test]
    fn fmt_corrupt() {
        let err = LedgerError::Corrupt {
            line: 42,
            msg: "bad line".into(),
        };
        assert_eq!(format!("{}", err), "AUDIT FAIL ledger line 42: bad line");
    }

    #[test]
    fn fmt_chain() {
        let err = LedgerError::Chain {
            line: 7,
            msg: "chain break".into(),
        };
        assert_eq!(format!("{}", err), "AUDIT FAIL chain line 7: chain break");
    }

    #[test]
    fn fmt_io_empty() {
        let err = LedgerError::Io("".to_string());
        assert_eq!(format!("{}", err), "io: ");
    }

    #[test]
    fn fmt_corrupt_long_msg() {
        let msg = "x".repeat(1000);
        let err = LedgerError::Corrupt {
            line: 1,
            msg: msg.clone(),
        };
        assert_eq!(format!("{}", err), format!("AUDIT FAIL ledger line 1: {}", msg));
    }

    #[test]
    fn fmt_adversarial_newlines() {
        let err = LedgerError::Io("line1\nline2\t\r".to_string());
        let s = format!("{}", err);
        assert_eq!(s, "io: line1\nline2\t\r");
    }
}
