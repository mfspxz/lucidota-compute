# Burn execution exec-1a0f4a4e2283

- ts: 2026-10-08T20:49:54Z
- lane: nvidia
- task_id: task-297a802533ff
- kind: testgen_rs (round 9)
- objective: generate 6 unit tests for sha_hex in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 9674f1aa90239d7c
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 17510
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-1a0f4a4e2283"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-1a0f4a4e2283.txt

## Output excerpt

#[cfg(test)]
mod tests_sha_hex {
    use super::sha_hex;

    #[test]
    fn test_empty_input() {
        assert_eq!(
            sha_hex(""),
            "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
        );
    }

    #[test]
    fn test_simple_ascii() {
        assert_eq!(
            sha_hex("abc"),
            "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
        );
    }

    #[test]
    fn test_unicode_input() {
        let s = "🦀 rust";
        let hash = sha_hex(s);
        assert_eq!(hash.len(), 64);
        assert!(hash.chars().all(|c| c.is_ascii_hexdigit()));
    }

    #[test]
    fn test_hash_length_is_64() {
        let hash = sha_hex("length-check");
        assert_eq!(hash.len(), 64);
    }

    #[test]
    fn test_hash_contains_only_hex_digits() {
        let hash = sha_hex("hex-only-check");
        assert!(hash.chars().all(|c| c.is_ascii_hexdigit()));
    }

    #[test]
    fn test_adversarial_null_bytes() {
        let s = "\0hello\0world\0";
        let hash = sha_hex(s);
        assert_eq!(hash.len(), 64);
        assert!(hash.chars().all(|c| c.is_ascii_hexdigit()));
    }
}
