# Burn execution exec-a57f53a5b725

- ts: 2026-10-08T20:56:19Z
- lane: nvidia
- task_id: task-cc10db90d629
- kind: testgen_rs (round 11)
- objective: generate 6 unit tests for sha_hex in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 4e5598cbb4e23108
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 12873
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-a57f53a5b725"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-a57f53a5b725.txt

## Output excerpt

#[cfg(test)]
mod tests_sha_hex {
    use super::sha_hex;

    #[test]
    fn test_empty() {
        let h = sha_hex("");
        assert_eq!(h.len(), 64);
        assert_eq!(
            h,
            "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
        );
    }

    #[test]
    fn test_single_ascii() {
        let h = sha_hex("a");
        assert_eq!(
            h,
            "ca978112ca1bbdcafac231b39a23dc4da786eff8147c4e72b9807785afee48bb"
        );
    }

    #[test]
    fn test_unicode() {
        let h = sha_hex("🦀");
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
        let s = "hello world";
        let h1 = sha_hex(s);
        let h2 = sha_hex(s);
        assert_eq!(h1, h2);
    }

    #[test]
    fn test_adversarial_hostile_caller() {
        let huge = std::iter::repeat('Z').take(10_000_000).collect::<String>();
        let h = sha_hex(&huge);
        assert_eq!(h.len(), 64);
        assert!(h.chars().all(|c| c.is_ascii_hexdigit()));
    }
}
