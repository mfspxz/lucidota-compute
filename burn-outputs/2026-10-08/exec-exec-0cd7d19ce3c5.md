# Burn execution exec-0cd7d19ce3c5

- ts: 2026-10-08T20:33:43Z
- lane: nvidia
- task_id: task-ea6860f84bf8
- kind: testgen_rs (round 4)
- objective: generate 6 unit tests for sha_hex in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: afffb079ac2f84bc
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 16407
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-0cd7d19ce3c5"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-0cd7d19ce3c5.txt

## Output excerpt

#[cfg(test)]
mod tests_sha_hex {
    use super::sha_hex;

    #[test]
    fn test_sha_hex_empty() {
        let hash = sha_hex("");
        assert_eq!(
            hash,
            "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
        );
    }

    #[test]
    fn test_sha_hex_abc() {
        let hash = sha_hex("abc");
        assert_eq!(
            hash,
            "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
        );
    }

    #[test]
    fn test_sha_hex_length_and_hex() {
        let input = "The quick brown fox jumps over the lazy dog";
        let hash = sha_hex(input);
        assert_eq!(hash.len(), 64);
        assert!(hash.chars().all(|c| c.is_ascii_hexdigit()));
    }

    #[test]
    fn test_sha_hex_long_input() {
        let input = "a".repeat(1_000_000);
        let hash = sha_hex(input);
        assert_eq!(hash.len(), 64);
        assert!(hash.chars().all(|c| c.is_ascii_hexdigit()));
    }

    #[test]
    fn test_sha_hex_unicode() {
        let input = "🦀"; // UTF-8: f0 9f a6 80
        let hash = sha_hex(input);
        assert_eq!(hash.len(), 64);
        assert!(hash.chars().all(|c| c.is_ascii_hexdigit()));
    }

    #[test]
    fn test_sha_hex_adversarial_hostile() {
        // Input containing control characters and a null byte (valid UTF-8)
        let input = "\u{0000}\u{0001}\u{0002}\u{001f}";
        let hash1 = sha_hex(input);
        let hash2 = sha_hex(input);
        assert_eq!(hash1, hash2); // deterministic
        assert_eq!(hash1.len(), 64);
        assert!(hash1.chars().all(|c| c.is_ascii_hexdigit()));
    }
}
