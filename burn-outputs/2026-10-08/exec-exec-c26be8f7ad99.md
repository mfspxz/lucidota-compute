# Burn execution exec-c26be8f7ad99

- ts: 2026-10-08T20:59:48Z
- lane: nvidia
- task_id: task-b23d0664d3cf
- kind: testgen_rs (round 12)
- objective: generate 6 unit tests for sha_hex in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: eb5fa0e56979c91e
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 23594
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-c26be8f7ad99"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-c26be8f7ad99.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_sha_hex {
    use super::sha_hex;
    use std::panic;

    #[test]
    fn test_sha_hex_empty() {
        let expected = "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855";
        assert_eq!(sha_hex(""), expected);
    }

    #[test]
    fn test_sha_hex_simple() {
        let expected = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad";
        assert_eq!(sha_hex("abc"), expected);
    }

    #[test]
    fn test_sha_hex_boundary_long() {
        let input = "a".repeat(1024);
        let hash = sha_hex(&input);
        assert_eq!(hash.len(), 64);
        assert!(hash.chars().all(|c| c.is_ascii_lowercase() || c.is_ascii_digit()));
    }

    #[test]
    fn test_sha_hex_no_panic_on_large_input() {
        let input = "x".repeat(10_000_000); // 10 MB
        let result = panic::catch_unwind(|| sha_hex(&input));
        assert!(result.is_ok(), "sha_hex should not panic on large input");
        let hash = result.unwrap();
        assert_eq!(hash.len(), 64);
    }

    #[test]
    fn test_sha_hex_no_panic_on_interior_null() {
        let input = "foo\0bar";
        let result = panic::catch_unwind(|| sha_hex(&input));
        assert!(result.is_ok(), "sha_hex should not panic on interior null");
        let hash = result.unwrap();
        assert_eq!(hash.len(), 64);
    }

    #[test]
    fn test_sha_hex_adversarial_hostile_caller() {
        let hostile: String = std::iter::repeat("😀🚀🌟💩🧠")
            .take(100_000)
            .collect();
        let hash = sha_hex(&hostile);
        assert_eq!(hash.len(), 64);
        assert_eq!(hash, sha_hex(&hostile));
    }
}
```
