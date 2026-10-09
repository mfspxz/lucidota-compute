# Burn execution exec-1c1bd905c0d6

- ts: 2026-10-08T21:00:10Z
- lane: nvidia
- task_id: task-c94c4f01a12f
- kind: testgen_rs (round 12)
- objective: generate 6 unit tests for fmt in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 2c9f3461acd6562f
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 20020
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-1c1bd905c0d6"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-1c1bd905c0d6.txt

## Output excerpt

#[cfg(test)]
mod tests_fmt {
    use super::*;
    use std::fmt::Write;

    #[test]
    fn fmt_io() {
        let err = StoreError::Io("test".into());
        let s = format!("{}", err);
        assert_eq!(s, "io: test");
    }

    #[test]
    fn fmt_corrupt() {
        let err = StoreError::Corrupt {
            file: "data.json".into(),
            line: 10,
            msg: "missing field".into(),
        };
        let s = format!("{}", err);
        assert_eq!(s, "AUDIT FAIL data.json line 10: missing field");
    }

    #[test]
    fn fmt_chain_boundary() {
        let err = StoreError::Chain {
            file: "".into(),
            line: 0,
            msg: "".into(),
        };
        let s = format!("{}", err);
        assert_eq!(s, "AUDIT FAIL  chain line 0: ");
    }

    #[test]
    fn fmt_semantic() {
        let err = StoreError::Semantic("unknown kind".into());
        let s = format!("{}", err);
        assert_eq!(s, "semantic: unknown kind");
    }

    #[test]
    fn fmt_io_error_message_contains_special_chars() {
        let err = StoreError::Io(r"line\n{}[}".into());
        let s = format!("{}", err);
        assert_eq!(s, format!("io: {}", r"line\n{}[}"));
    }

    #[test]
    fn fmt_corrupt_adversarial_file_with_format_specifiers() {
        let err = StoreError::Corrupt {
            file: "%n%s%{}".into(),
            line: 999,
            msg: "%x".into(),
        };
        let s = format!("{}", err);
        assert_eq!(s, format!("AUDIT FAIL %n%s%{{}} line 999: %x"));
    }
}
