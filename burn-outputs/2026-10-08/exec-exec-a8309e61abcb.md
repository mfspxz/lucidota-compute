# Burn execution exec-a8309e61abcb

- ts: 2026-10-08T21:03:58Z
- lane: nvidia
- task_id: task-0fc800fe8646
- kind: testgen_rs (round 13)
- objective: generate 6 unit tests for fmt in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 71b3d2571a154449
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 52955
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-a8309e61abcb"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-a8309e61abcb.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_fmt {
    use super::*;
    use std::fmt::Write;

    #[test]
    fn fmt_io_empty_message() {
        let err = StoreError::Io(String::new());
        let mut s = String::new();
        write!(s, "{}", err).unwrap();
        assert_eq!(s, "io: ");
    }

    #[test]
    fn fmt_io_nonempty() {
        let err = StoreError::Io("disk full".to_string());
        let mut s = String::new();
        write!(s, "{}", err).unwrap();
        assert_eq!(s, "io: disk full");
    }

    #[test]
    fn fmt_corrupt_boundary_line_zero() {
        let err = StoreError::Corrupt {
            file: "test.json".to_string(),
            line: 0,
            msg: "corrupt".to_string(),
        };
        let mut s = String::new();
        write!(s, "{}", err).unwrap();
        assert_eq!(s, "AUDIT FAIL test.json line 0: corrupt");
    }

    #[test]
    fn fmt_chain_normal() {
        let err = StoreError::Chain {
            file: "ledger.dat".to_string(),
            line: 42,
            msg: "link broken".to_string(),
        };
        let mut s = String::new();
        write!(s, "{}", err).unwrap();
        assert_eq!(s, "AUDIT FAIL ledger.dat chain line 42: link broken");
    }

    #[test]
    fn fmt_semantic_empty() {
        let err = StoreError::Semantic(String::new());
        let mut s = String::new();
        write!(s, "{}", err).unwrap();
        assert_eq!(s, "semantic: ");
    }

    #[test]
    fn fmt_adversarial_long_strings() {
        let long = "x".repeat(10_000);
        let err = StoreError::Corrupt {
            file: long.clone(),
            line: 1,
            msg: long.clone(),
        };
        let mut s = String::new();
        write!(s, "{}", err).unwrap();
        assert!(s.starts_with("AUDIT FAIL "));
        assert!(s.contains(" line 1: "));
        assert!(s.contains(&long));
    }
}
```
