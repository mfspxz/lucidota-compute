# Burn execution exec-78b9e5dbe9c2

- ts: 2026-10-08T20:12:00Z
- lane: nvidia
- task_id: task-472f3ed4e741
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for fmt in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 1f2b62bb45596794
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15951
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-78b9e5dbe9c2"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-78b9e5dbe9c2.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_fmt {
    use super::*;

    #[test]
    fn fmt_io_normal() {
        let err = LedgerError::Io("disk full".to_string());
        assert_eq!(format!("{}", err), "io: disk full");
    }

    #[test]
    fn fmt_corrupt_normal() {
        let err = LedgerError::Corrupt {
            line: 10,
            msg: "invalid checksum".into(),
        };
        assert_eq!(format!("{}", err), "AUDIT FAIL ledger line 10: invalid checksum");
    }

    #[test]
    fn fmt_chain_normal() {
        let err = LedgerError::Chain {
            line: 3,
            msg: "missing link".into(),
        };
        assert_eq!(format!("{}", err), "AUDIT FAIL chain line 3: missing link");
    }

    #[test]
    fn fmt_io_empty_message() {
        let err = LedgerError::Io("".to_string());
        assert_eq!(format!("{}", err), "io: ");
    }

    #[test]
    fn fmt_corrupt_special_chars() {
        let err = LedgerError::Corrupt {
            line: 7,
            msg: "line\nwith\nnewline and {braces}".into(),
        };
        let s = format!("{}", err);
        assert_eq!(s, "AUDIT FAIL ledger line 7: line\nwith\nnewline and {braces}");
    }

    #[test]
    fn fmt_adversarial_format_injection() {
        let err = LedgerError::Io("{}: {} :: %n".to_string());
        let s = format!("{}", err);
        assert_eq!(s, "io: {}: {} :: %n");
    }
}
```
