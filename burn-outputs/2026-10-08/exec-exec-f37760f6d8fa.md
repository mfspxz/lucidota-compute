# Burn execution exec-f37760f6d8fa

- ts: 2026-10-08T20:27:41Z
- lane: nvidia
- task_id: task-9e2cd67c3f69
- kind: testgen_rs (round 2)
- objective: generate 6 unit tests for fmt in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: dbd384aa603b1991
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 17947
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-f37760f6d8fa"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-f37760f6d8fa.txt

## Output excerpt

#[cfg(test)]
mod tests_fmt {
    use super::*;
    use std::fmt::Write;

    #[test]
    fn fmt_io_error() {
        let err = StoreError::Io("disk full".to_string());
        let mut s = String::new();
        write!(&mut s, "{}", err).expect("fmt should not fail");
        assert_eq!(s, "io: disk full");
    }

    #[test]
    fn fmt_corrupt_error() {
        let err = StoreError::Corrupt {
            file: "ledger.json".to_string(),
            line: 42,
            msg: "missing field".to_string(),
        };
        let mut s = String::new();
        write!(&mut s, "{}", err).expect("fmt should not fail");
        assert_eq!(s, "AUDIT FAIL ledger.json line 42: missing field");
    }

    #[test]
    fn fmt_chain_error() {
        let err = StoreError::Chain {
            file: "chain.log".to_string(),
            line: 7,
            msg: "hash mismatch".to_string(),
        };
        let mut s = String::new();
        write!(&mut s, "{}", err).expect("fmt should not fail");
        assert_eq!(s, "AUDIT FAIL chain.log line 7: hash mismatch");
    }

    #[test]
    fn fmt_semantic_error() {
        let err = StoreError::Semantic("unknown kind".to_string());
        let mut s = String::new();
        write!(&mut s, "{}", err).expect("fmt should not fail");
        assert_eq!(s, "semantic: unknown kind");
    }

    #[test]
    fn fmt_boundary_empty_messages() {
        let err = StoreError::Io("".to_string());
        let mut s = String::new();
        write!(&mut s, "{}", err).expect("fmt should not fail");
        assert_eq!(s, "io: ");

        let err = StoreError::Semantic("".to_string());
        let mut s = String::new();
        write!(&mut s, "{}", err).expect("fmt should not fail");
        assert_eq!(s, "semantic: ");
    }

    #[test]
    fn fmt_adversarial_file_with_braces() {
        let err = StoreError::Corrupt {
            file: "{file} {line}".to_string(),
            line: 99,
            msg: "msg {msg}".to_string(),
        };
        let mut s = String::new();
        write!(&mut s, "{}", err).expect("fmt should not fail");
        assert_eq!(s, "AUDIT FAIL {file} {line} line 99: msg {msg}");
    }
}
