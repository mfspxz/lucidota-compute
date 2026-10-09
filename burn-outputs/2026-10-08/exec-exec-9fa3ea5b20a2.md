# Burn execution exec-9fa3ea5b20a2

- ts: 2026-10-08T21:16:04Z
- lane: nvidia
- task_id: task-02776b09d068
- kind: testgen_rs (round 17)
- objective: generate 6 unit tests for sha_hex in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 8703f376a489dee5
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=no, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 17509
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-9fa3ea5b20a2"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-9fa3ea5b20a2.txt

## Output excerpt

#[cfg(test)]
mod tests_sha_hex {
    use super::sha_hex;

    #[test]
    fn test_empty_string() {
        assert_eq!(
            sha_hex(""),
            "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
        );
    }

    #[test]
    fn test_ascii_character() {
        assert_eq!(
            sha_hex("a"),
            "ca978112ca1bbdcafac231b39a23dc4da786eff8147c4e72b9807785afee48bb"
        );
    }

    #[test]
    fn test_output_length_is_64_hex_chars() {
        let s = "The quick brown fox jumps over the lazy dog";
        let h = sha_hex(s);
        assert_eq!(h.len(), 64);
        assert!(h.chars().all(|c| c.is_ascii_hexdigit()));
    }

    #[test]
    fn test_deterministic_same_input_same_output() {
        let s = "determinism";
        let h1 = sha_hex(s);
        let h2 = sha_hex(s);
        assert_eq!(h1, h2);
    }

    #[test]
    fn test_avalanche_small_change() {
        let s1 = "abc";
        let s2 = "abd";
        let h1 = sha_hex(s1);
        let h2 = sha_hex(s2);
        assert_ne!(h1, h2);
    }

    #[test]
    fn test_large_input_does_not_panic() {
        let big = std::iter::repeat("0123456789abcdef")
            .take(10_000_000 / 16)
            .collect::<String>();
        let _ = sha_hex(&big);
    }
}
