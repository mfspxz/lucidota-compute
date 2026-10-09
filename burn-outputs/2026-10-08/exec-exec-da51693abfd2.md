# Burn execution exec-da51693abfd2

- ts: 2026-10-08T20:36:25Z
- lane: nvidia
- task_id: task-a48ad6a9a70a
- kind: testgen_rs (round 5)
- objective: generate 6 unit tests for sha in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 143390880685302c
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 16102
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-da51693abfd2"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-da51693abfd2.txt

## Output excerpt

#[cfg(test)]
mod tests_sha {
    use super::sha;

    #[test]
    fn test_sha_empty() {
        assert_eq!(
            sha(""),
            "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
        );
    }

    #[test]
    fn test_sha_hello() {
        assert_eq!(
            sha("hello"),
            "2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824"
        );
    }

    #[test]
    fn test_sha_unicode_boundary() {
        let h = sha("🦀");
        assert_eq!(h.len(), 64);
        assert!(h.chars().all(|c| c.is_ascii_hexdigit()));
    }

    #[test]
    fn test_sha_long_input() {
        let input = "a".repeat(1_000_000);
        let h = sha(&input);
        assert_eq!(h.len(), 64);
        assert!(h.chars().all(|c| c.is_ascii_hexdigit()));
    }

    #[test]
    fn test_sha_deterministic() {
        let input = "deterministic-test";
        let h1 = sha(input);
        let h2 = sha(input);
        assert_eq!(h1, h2);
    }

    #[test]
    fn test_sha_adversarial_null_bytes() {
        let input = "\0hello\0world\0";
        let h = sha(input);
        assert_eq!(h.len(), 64);
        assert!(h.chars().all(|c| c.is_ascii_hexdigit()));
    }
}
