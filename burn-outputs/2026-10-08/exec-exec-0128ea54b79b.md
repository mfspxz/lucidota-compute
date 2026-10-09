# Burn execution exec-0128ea54b79b

- ts: 2026-10-08T20:21:09Z
- lane: nvidia
- task_id: task-0b85fc962dc7
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for fmt in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: fd638e48fd55eaa5
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 12218
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-0128ea54b79b"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-0128ea54b79b.txt

## Output excerpt

#[cfg(test)]
mod tests_fmt {
    use super::*;
    use std::fmt;

    #[test]
    fn test_fmt_io() {
        let err = StoreError::Io("disk full".to_string());
        assert_eq!(format!("{}", err), "io: disk full");
    }

    #[test]
    fn test_fmt_corrupt() {
        let err = StoreError::Corrupt {
            file: "ledger.json".into(),
            line: 42,
            msg: "missing field".into(),
        };
        assert_eq!(format!("{}", err), "AUDIT FAIL ledger.json line 42: missing field");
    }

    #[test]
    fn test_fmt_chain() {
        let err = StoreError::Chain {
            file: "chain.log".into(),
            line: 7,
            msg: "link broken".into(),
        };
        assert_eq!(format!("{}", err), "AUDIT FAIL chain.log line 7: link broken");
    }

    #[test]
    fn test_fmt_io_empty_message() {
        let err = StoreError::Io("".to_string());
        assert_eq!(format!("{}", err), "io: ");
    }

    #[test]
    fn test_fmt_corrupt_special_chars() {
        let err = StoreError::Corrupt {
            file: "file\nwith\t".into(),
            line: 0,
            msg: "msg\r\n".into(),
        };
        let expected = format!("AUDIT FAIL file\\nwith\\t line 0: msg\\r\\n");
        assert_eq!(format!("{}", err), expected);
    }

    #[test]
    fn test_fmt_adversarial_large() {
        let big = "x".repeat(10_000);
        let err = StoreError::Semantic(big.clone());
        assert_eq!(format!("{}", err), format!("semantic: {}", big));
    }
}
