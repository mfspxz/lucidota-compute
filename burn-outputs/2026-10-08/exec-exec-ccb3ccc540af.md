# Burn execution exec-ccb3ccc540af

- ts: 2026-10-08T20:37:02Z
- lane: nvidia
- task_id: task-ec3c6b5bc5d6
- kind: testgen_rs (round 5)
- objective: generate 6 unit tests for sha_hex in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: cad6af550f5d9920
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21784
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-ccb3ccc540af"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-ccb3ccc540af.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_sha_hex {
    use super::*;

    #[test]
    fn test_sha_hex_empty() {
        assert_eq!(sha_hex(""), "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855");
    }

    #[test]
    fn test_sha_hex_single_char() {
        assert_eq!(sha_hex("a"), "ca978112ca1bbdcafac231b39a23dc4da786eff8147c4e72b9807785afee48bb");
    }

    #[test]
    fn test_sha_hex_boundary_unicode() {
        let hash = sha_hex("🦀");
        assert_eq!(hash.len(), 64);
        assert!(hash.chars().all(|c| c.is_ascii_hexdigit()));
    }

    #[test]
    fn test_sha_hex_deterministic() {
        let s = "test determinism";
        let h1 = sha_hex(s);
        let h2 = sha_hex(s);
        assert_eq!(h1, h2);
    }

    #[test]
    fn test_sha_hex_length_always_64() {
        for s in &["", "a", "hello world", "🦀🦀🦀"] {
            let h = sha_hex(s);
            assert_eq!(h.len(), 64, "input: {:?}", s);
        }
    }

    #[test]
    fn test_sha_hex_adversarial_large_input() {
        let big = std::iter::repeat('a').take(10_
