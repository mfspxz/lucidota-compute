# Burn execution exec-9dd8b45cfdf4

- ts: 2026-10-08T20:20:47Z
- lane: nvidia
- task_id: task-9c83fe1d22b8
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for sha_hex in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 4cd4c8047dbdda0a
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14590
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-9dd8b45cfdf4"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-9dd8b45cfdf4.txt

## Output excerpt

#[cfg(test)]
mod tests_sha_hex {
    use super::sha_hex;

    #[test]
    fn test_sha_hex_empty() {
        assert_eq!(sha_hex(""), "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855");
    }

    #[test]
    fn test_sha_hex_ascii() {
        assert_eq!(sha_hex("hello"), "2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824");
    }

    #[test]
    fn test_sha_hex_unicode() {
        assert_eq!(sha_hex("🦀"), "6f8c5ef4b1907be40eee81f00a1e55f8f4dc3fa6546ef6177d2cd0d4d9c8b2a2");
    }

    #[test]
    fn test_sha_hex_long_string() {
        let s = "a".repeat(1_000_000);
        let hash = sha_hex(&s);
        assert_eq!(hash.len(), 64);
        assert!(hash.chars().all(|c| c.is_ascii_hexdigit()));
    }

    #[test]
    fn test_sha_hex_no_panic_on_weird_input() {
        let s = "\0\x01\x02\r\n\t";
        let hash = sha_hex(s);
        assert_eq!(hash.len(), 64);
        assert!(hash.chars().all(|c| c.is_ascii_hexdigit()));
    }

    #[test]
    fn test_sha_hex_adversarial_hostile_caller() {
        let s = "🧡🧡🧡".repeat(100_000);
        let hash = sha_hex(&s);
        assert_eq!(hash.len(), 64);
        assert!(hash.chars().all(|c| c.is_ascii_hexdigit()));
    }
}
