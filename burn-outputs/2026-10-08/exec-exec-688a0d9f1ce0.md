# Burn execution exec-688a0d9f1ce0

- ts: 2026-10-08T20:40:11Z
- lane: nvidia
- task_id: task-33bb47d12d01
- kind: testgen_rs (round 6)
- objective: generate 6 unit tests for sha_hex in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 715555293ad3d90f
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 16815
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-688a0d9f1ce0"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-688a0d9f1ce0.txt

## Output excerpt

#[cfg(test)]
mod tests_sha_hex {
    use super::sha_hex;

    #[test]
    fn sha_hex_empty_string() {
        let expected = "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855";
        assert_eq!(sha_hex(""), expected);
    }

    #[test]
    fn sha_hex_single_ascii() {
        let hash = sha_hex("a");
        assert_eq!(hash.len(), 64);
        assert!(hash.chars().all(|c| c.is_ascii_hexdigit()));
    }

    #[test]
    fn sha_hex_unicode_emoji() {
        let hash = sha_hex("🦀");
        assert_eq!(hash.len(), 64);
        assert!(hash.chars().all(|c| c.is_ascii_hexdigit()));
    }

    #[test]
    fn sha_hex_length_is_constant() {
        let s = "the quick brown fox jumps over the lazy dog";
        let hash = sha_hex(s);
        assert_eq!(hash.len(), 64);
    }

    #[test]
    fn sha_hex_output_is_hex_only() {
        let s = "✨🚀✨🚀✨🚀";
        let hash = sha_hex(s);
        assert!(hash.chars().all(|c| c.is_ascii_hexdigit()));
    }

    #[test]
    fn sha_hex_resists_large_input() {
        let big = vec!['z'; 1_000_000].into_iter().collect::<String>();
        let hash = sha_hex(big);
        assert_eq!(hash.len(), 64);
        assert!(hash.chars().all(|c| c.is_ascii_hexdigit()));
    }
}
