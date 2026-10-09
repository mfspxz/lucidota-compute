# Burn execution exec-606bd4fed28e

- ts: 2026-10-08T21:00:13Z
- lane: nvidia
- task_id: task-cbf4b3bc5bd7
- kind: testgen_rs (round 12)
- objective: generate 6 unit tests for allowed_fields in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: d0463b6d79e174e3
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14557
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-606bd4fed28e"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-606bd4fed28e.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_allowed_fields {
    use super::allowed_fields;

    #[test]
    fn test_constitution_fields() {
        let fields = allowed_fields("constitution");
        assert_eq!(fields.len(), 13);
        assert!(fields.contains(&"kind"));
        assert!(fields.contains(&"statement"));
        assert!(fields.contains(&"supersedes"));
    }

    #[test]
    fn test_contracts_fields() {
        let fields = allowed_fields("contracts");
        assert_eq!(fields.len(), 15);
        assert!(fields.contains(&"subject"));
        assert!(fields.contains(&"inputs"));
        assert!(fields.contains(&"outputs"));
        assert!(fields.contains(&"status"));
    }

    #[test]
    fn test_boundary_unknown_kind_returns_empty() {
        assert!(allowed_fields("unknown").is_empty());
        assert!(allowed_fields("").is_empty());
        assert!(allowed_fields("constitution ").is_empty());
    }

    #[test]
    fn test_error_path_wrong_case() {
        assert!(allowed_fields("CONSTITUTION").is_empty());
        assert!(allowed_fields("Contracts").is_empty());
    }

    #[test]
    fn test_error_path_special_characters() {
        assert!(allowed_fields("constitution!").is_empty());
        assert!(allowed_fields("c0nstitu7ion").is_empty());
    }

    #[test]
    fn test_adversarial_long_unicode_kind() {
        let big_kind = "🦀".repeat(10_000);
        let fields = allowed_fields(&big_kind);
        assert!(fields.is_empty());
        for _ in 0..100 {
            assert!(allowed_fields(&big_kind).is_empty());
        }
    }
}
```
