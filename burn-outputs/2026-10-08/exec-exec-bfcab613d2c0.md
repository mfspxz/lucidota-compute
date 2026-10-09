# Burn execution exec-bfcab613d2c0

- ts: 2026-10-08T20:50:11Z
- lane: nvidia
- task_id: task-921ec09f94ab
- kind: testgen_rs (round 9)
- objective: generate 6 unit tests for fmt in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 2e3e7e24a3bd3bd2
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 11034
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-bfcab613d2c0"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-bfcab613d2c0.txt

## Output excerpt

#[cfg(test)]
mod tests_fmt {
    use super::*;
    use std::fmt::Write;

    #[test]
    fn test_fmt_io_happy() {
        let err = StoreError::Io("disk full".to_string());
        assert_eq!(format!("{}", err), "io: disk full");
    }

    #[test]
    fn test_fmt_corrupt_happy() {
        let err = StoreError::Corrupt {
            file: "ledger.json".into(),
            line: 42,
            msg: "missing field".into(),
        };
        assert_eq!(
            format!("{}", err),
            "AUDIT FAIL ledger.json line 42: missing field"
        );
    }

    #[test]
    fn test_fmt_semantic_happy() {
        let err = StoreError::Semantic("unknown kind".to_string());
        assert_eq!(format!("{}", err), "semantic: unknown kind");
    }

    #[test]
    fn test_fmt_io_boundary() {
        let err = StoreError::Io("".to_string());
        assert_eq!(format!("{}", err), "io: ");
    }

    #[test]
    fn test_fmt_corrupt_boundary() {
        let err = StoreError::Corrupt {
            file: "".into(),
            line: 0,
            msg: "".into(),
        };
        assert_eq!(format!("{}", err), "AUDIT FAIL  line 0: ");
    }

    #[test]
    fn test_fmt_adversarial() {
        // Hostile input with braces, newlines, unicode, and extreme length
        let hostile = "{} {}} {{\n\u{1F600}";
        let err = StoreError::Corrupt {
            file: hostile.clone().into(),
            line: 9999,
            msg: hostile.repeat(100).into(),
        };
        let out = format!("{}", err);
        // Ensure it does not panic and contains the expected prefixes
        assert!(out.starts_with("AUDIT FAIL "));
        assert!(out.contains("line 9999:"));
    }
}
