# Burn execution exec-71057649fdb1

- ts: 2026-10-08T20:26:48Z
- lane: nvidia
- task_id: task-2b8b6e2bf5b8
- kind: testgen_rs (round 2)
- objective: generate 6 unit tests for sha in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 8b0018cfacb01889
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 20095
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-71057649fdb1"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-71057649fdb1.txt

## Output excerpt

Internal reasoning: Need to test the sha function (SHA-256 hex digest) with happy-path, boundary, error-path, and adversarial cases. Use only std and crate items. Verify known digests, length, hex-only output, uniqueness, and resistance to large/unusual inputs.

[`cfg(test)`] mod tests_sha {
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
    fn test_sha_boundary_long() {
        let s = "a".repeat(1_000_000);
        let h = sha(&s);
        assert_eq!(h.len(), 64);
        assert!(h.chars().all(|c| c.is_ascii_hexdigit()));
    }

    #[test]
    fn test_sha_output_always_64_hex() {
        for &s in &["", "x", "1234567890", "🦀rust🦀"] {
            let h = sha(s);
            assert_eq!(h.len(), 64);
            assert!(h.chars().all(|c| c.is_ascii_hexdigit()));
        }
    }

    #[test]
    fn test_sha_distinct_inputs_produce_distinct_hashes() {
        let a = sha("foo");
        let b = sha("bar");
        assert_ne!(a, b);
    }

    #[test]
    fn test_sha_adversarial_large_unicode() {
        let s = "🚀".repeat(100_000);
        let h = sha(&s);
        assert_eq!(h.len(), 64);
        assert!(h.chars().all(|c| c.is_ascii_hexdigit()));
    }
}
