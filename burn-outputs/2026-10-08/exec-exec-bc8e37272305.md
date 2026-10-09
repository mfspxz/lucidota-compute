# Burn execution exec-bc8e37272305

- ts: 2026-10-08T20:13:08Z
- lane: nvidia
- task_id: task-d4b209f2bab7
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for sha_hex in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 8512c0dff0648a20
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15134
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-bc8e37272305"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-bc8e37272305.txt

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
    fn test_ascii_input() {
        assert_eq!(
            sha_hex("hello"),
            "2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824"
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
    fn test_null_byte_input() {
        let s = "\0hello\0world";
        let hash = sha_hex(s);
        assert_eq!(hash.len(), 64);
        assert!(hash.chars().all(|c| c.is_ascii_hexdigit()));
    }

    #[test]
    fn test_whitespace_only_input() {
        let s = "   \t\n  ";
        let hash = sha_hex(s);
        assert_eq!(hash.len(), 64);
        assert!(hash.chars().all(|c| c.is_ascii_hexdigit()));
    }

    #[test]
    fn test_large_input_adversarial() {
        let s = "a".repeat(1_000_000);
        let hash = sha_hex(&s);
        assert_eq!(hash.len(), 64);
        assert!(hash.chars().all(|c| c.is_ascii_hexdigit()));
    }
}
