# Burn execution exec-66c213da9ba9

- ts: 2026-10-08T20:37:17Z
- lane: nvidia
- task_id: task-712c283f01dd
- kind: testgen_rs (round 5)
- objective: generate 6 unit tests for fmt in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: c6eed48526516a8c
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 11771
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-66c213da9ba9"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-66c213da9ba9.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_fmt {
    use super::*;
    use std::fmt::Write;

    #[test]
    fn fmt_io_variant() {
        let err = StoreError::Io("disk full".into());
        let mut s = String::new();
        write!(s, "{}", err).unwrap();
        assert_eq!(s, "io: disk full");
    }

    #[test]
    fn fmt_corrupt_variant() {
        let err = StoreError::Corrupt {
            file: "ledger.json".into(),
            line: 42,
            msg: "invalid JSON".into(),
        };
        let mut s = String::new();
        write!(s, "{}", err).unwrap();
        assert_eq!(s, "AUDIT FAIL ledger.json line 42: invalid JSON");
    }

    #[test]
    fn fmt_chain_variant_boundary() {
        let err = StoreError::Chain {
            file: "".into(),
            line: 0,
            msg: "".into(),
        };
        let mut s = String::new();
        write!(s, "{}", err).unwrap();
        assert_eq!(s, "AUDIT FAIL  chain line 0: ");
    }

    #[test]
    fn fmt_semantic_variant() {
        let err = StoreError::Semantic("unknown kind".into());
        let mut s = String::new();
        write!(s, "{}", err).unwrap();
        assert_eq!(s, "semantic: unknown kind");
    }

    #[test]
    fn fmt_error_path_non_panic() {
        let err = StoreError::Corrupt {
            file: "\x00\x01\x02".into(),
            line: usize::MAX,
            msg: "\n\r\t".into(),
        };
        let _ = format!("{}", err); // should not panic
    }

    #[test]
    fn fmt_adversarial_hostile_caller() {
        let big = "A".repeat(10_000);
        let err = StoreError::Io(big.clone());
        let formatted = format!("{}", err);
        assert!(formatted.starts_with("io: "));
        assert_eq!(formatted.len(), 4 + big.len());
    }
}
```
