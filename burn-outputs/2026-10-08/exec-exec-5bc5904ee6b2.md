# Burn execution exec-5bc5904ee6b2

- ts: 2026-10-08T20:43:28Z
- lane: nvidia
- task_id: task-921fd043048a
- kind: testgen_rs (round 7)
- objective: generate 6 unit tests for sha_hex in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: c5c6cda126b76057
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19718
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-5bc5904ee6b2"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-5bc5904ee6b2.txt

## Output excerpt

#[cfg(test)]
mod tests_sha_hex {
    use super::sha_hex;

    #[test]
    fn test_empty_string() {
        let h = sha_hex("");
        let expected = "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855";
        assert_eq!(h, expected);
    }

    #[test]
    fn test_simple_ascii() {
        let h = sha_hex("hello");
        let expected = "2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824";
        assert_eq!(h, expected);
    }

    #[test]
    fn test_unicode() {
        let h = sha_hex("😀");
        assert_eq!(h.len(), 64);
        assert!(h.chars().all(|c| c.is_ascii_hexdigit()));
    }

    #[test]
    fn test_long_input() {
        let s = "a".repeat(1_000_000);
        let h = sha_hex(&s);
        assert_eq!(h.len(), 64);
        assert!(h.chars().all(|c| c.is_ascii_hexdigit()));
    }

    #[test]
    fn test_deterministic() {
        let s = "test-deterministic";
        let h1 = sha_hex(s);
        let h2 = sha_hex(s);
        assert_eq!(h1, h2);
    }

    #[test]
    fn test_adversarial_hostile_input() {
        let s = "\0".repeat(10_000) + "😀🚀💣" + &"A".repeat(100_000);
        let h = sha_hex(&s);
        assert_eq!(h.len(), 64);
        assert!(h.chars().all(|c| c.is_ascii_hexdigit()));
    }
}
