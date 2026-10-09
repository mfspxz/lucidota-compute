# Burn execution exec-bbaca049185f

- ts: 2026-10-08T20:30:58Z
- lane: nvidia
- task_id: task-a5d54c346272
- kind: testgen_rs (round 3)
- objective: generate 6 unit tests for fmt in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 4c7c07a57f25436d
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21651
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-bbaca049185f"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-bbaca049185f.txt

## Output excerpt

#[cfg(test)]
mod tests_fmt {
    use super::*;

    #[test]
    fn test_fmt_io() {
        let err = StoreError::Io("test error".to_string());
        let mut s = String::new();
        write!(s, "{}", err).expect("fmt should not fail");
        assert_eq!(s, "io: test error");
    }

    #[test]
    fn test_fmt_semantic() {
        let err = StoreError::Semantic("semantic issue".into());
        let mut s = String::new();
        write!(s, "{}", err).expect("fmt should not fail");
        assert_eq!(s, "semantic: semantic issue");
    }

    #[test]
    fn test_fmt_corrupt() {
        let err = StoreError::Corrupt {
            file: "data.json".into(),
            line: 42,
            msg: "missing field".into(),
        };
        let mut s = String::new();
        write!(s, "{}", err).expect("fmt should not fail");
        assert_eq!(s, "AUDIT FAIL data.json line 42: missing field");
    }

    #[test]
    fn test_fmt_chain() {
        let err = StoreError::Chain {
            file: "ledger.log".into(),
            line: 7,
            msg: "hash mismatch".into(),
        };
        let mut s = String::new();
        write!(s, "{}", err).expect("fmt should not fail");
        assert_eq!(s, "AUDIT FAIL ledger.log line 7: hash mismatch");
    }

    #[test]
    fn test_fmt_boundary_values() {
        let err = StoreError::Corrupt {
            file: "".into(),
            line: 0,
            msg: "".into(),
        };
        let mut s = String::new();
        write!(s, "{}", err).expect("fmt should not fail");
        assert_eq!(s, "AUDIT FAIL  line 0: ");

        let err = StoreError::Chain {
            file: "".into(),
            line: 0,
            msg: "".into(),
        };
        let mut s = String::new();
        write!(s, "{}", err).expect("fmt should not fail");
        assert_eq!(s, "AUDIT FAIL  line 0: ");
    }

    #[test]
    fn test_fmt_adversarial() {
        let file = r"{} {}\n\u{1F600}";
        let msg = r"{} {}\n\u{2603}";
        let err = StoreError::Corrupt {
            file: file.into(),
            line: 999,
            msg: msg.into(),
        };
        let mut s = String::new();
        write!(s, "{}", err).expect("fmt should not fail");
        let expected = format!("AUDIT FAIL {} line 999: {}", file, msg);
        assert_eq!(s, expected);
    }
}
