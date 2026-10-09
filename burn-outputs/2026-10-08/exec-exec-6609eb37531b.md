# Burn execution exec-6609eb37531b

- ts: 2026-10-08T20:47:16Z
- lane: nvidia
- task_id: task-603083485c73
- kind: testgen_rs (round 8)
- objective: generate 6 unit tests for fmt in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: bacc4ec7dd3921fc
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 29594
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-6609eb37531b"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-6609eb37531b.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_fmt {
    use super::StoreError;

    #[test]
    fn fmt_io_happy() {
        let err = StoreError::Io("something went wrong".to_string());
        assert_eq!(format!("{}", err), "io: something went wrong");
    }

    #[test]
    fn fmt_semantic_boundary() {
        let err = StoreError::Semantic("".to_string());
        assert_eq!(format!("{}", err), "semantic: ");
    }

    #[test]
    fn fmt_corrupt_normal() {
        let err = StoreError::Corrupt {
            file: "data/store.log".to_string(),
            line: 42,
            msg: "failed to parse".to_string(),
        };
        assert_eq!(
            format!("{}", err),
            "AUDIT FAIL data/store.log line 42: failed to parse"
        );
    }

    #[test]
    fn fmt_chain_error_path() {
        let err = StoreError::Chain {
            file: "ledger".to_string(),
            line: 0,
            msg: "link broken".to_string(),
        };
        assert_eq!(format!("{}", err), "AUDIT FAIL ledger chain line 0: link broken");
    }

    #[test]
    fn fmt_corrupt_error_path_special_chars() {
        let err = StoreError::Corrupt {
            file: "weird{}.txt".to_string(),
            line: 999_999,
            msg: "{} {} {}".to_string(),
        };
        let s = format!("{}", err);
        assert!(s.starts_with("AUDIT FAIL weird{}.txt line 999999: {} {} {}"));
    }

    #[test]
    fn fmt_adversarial
