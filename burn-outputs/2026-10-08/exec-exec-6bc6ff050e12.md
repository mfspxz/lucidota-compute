# Burn execution exec-6bc6ff050e12

- ts: 2026-10-08T20:53:31Z
- lane: nvidia
- task_id: task-e4b1ae461baf
- kind: testgen_rs (round 10)
- objective: generate 6 unit tests for fmt in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 7f12d3a8e4f014b0
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15954
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-6bc6ff050e12"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-6bc6ff050e12.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_fmt {
    use super::StoreError;
    use std::fmt::Write;

    #[test]
    fn test_io_happy_path() {
        let err = StoreError::Io("ok".to_string());
        let s = format!("{}", err);
        assert_eq!(s, "io: ok");
    }

    #[test]
    fn test_corrupt_happy_path() {
        let err = StoreError::Corrupt {
            file: "ledger.json".into(),
            line: 10,
            msg: "bad checksum".into(),
        };
        let s = format!("{}", err);
        assert_eq!(s, "AUDIT FAIL ledger.json line 10: bad checksum");
    }

    #[test]
    fn test_chain_happy_path_boundary() {
        // boundary: line 0 and empty message
        let err = StoreError::Chain {
            file: "x".into(),
            line: 0,
            msg: "".into(),
        };
        let s = format!("{}", err);
        assert_eq!(s, "AUDIT FAIL x chain line 0: ");
    }

    #[test]
    fn test_semantic_error_path_special_chars() {
        let err = StoreError::Semantic(
            "line\nwith\tquote\" and \\ backslash".into(),
        );
        let s = format!("{}", err);
        assert_eq!(
            s,
            "semantic: line\nwith\tquote\" and \\ backslash"
        );
    }

    #[test]
    fn test_corrupt_error_path_empty_and_unicode() {
        let err = StoreError::Corrupt {
            file: "".into(),
            line: 42,
            msg: "😀".into(),
        };
        let s = format!("{}", err);
        assert_eq!(s, "AUDIT FAIL  line 42: 😀");
    }

    #[test]
    fn test_adversarial_large_inputs() {
        let huge = "Z".repeat(50_000);
        let err = StoreError::Io(huge.clone());
        let s = format!("{}", err);
        assert_eq!(s, format!("io: {}", huge));

        let err2 = StoreError::Corrupt {
            file: huge.clone(),
            line: usize::MAX,
            msg: huge.clone(),
        };
        let s2 = format!("{}", err2);
        assert_eq!(
            s2,
            format!(
                "AUDIT FAIL {} line {}: {}",
                huge,
                usize::MAX,
                huge
            )
        );
    }
}
```
