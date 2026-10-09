# Burn execution exec-63c0ceeb6e01

- ts: 2026-10-08T21:15:32Z
- lane: nvidia
- task_id: task-6ba9023fca61
- kind: testgen_rs (round 17)
- objective: generate 6 unit tests for sha in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 4aa344391b16f4a4
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=no, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 16090
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-63c0ceeb6e01"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-63c0ceeb6e01.txt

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
    fn test_sha_ascii() {
        assert_eq!(
            sha("hello"),
            "2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824"
        );
    }

    #[test]
    fn test_sha_unicode() {
        let hash = sha("🦀rust🦀");
        assert_eq!(hash.len(), 64);
        assert!(hash.chars().all(|c| c.is_ascii_hexdigit()));
    }

    #[test]
    fn test_sha_output_is_hex_lowercase() {
        let hash = sha("test");
        assert_eq!(hash.len(), 64);
        assert!(hash.chars().all(|c| c.is_ascii_hexdigit() && c.is_lowercase()));
    }

    #[test]
    fn test_sha_deterministic() {
        let s = "same input";
        let h1 = sha(s);
        let h2 = sha(s);
        assert_eq!(h1, h2);
    }

    #[test]
    fn test_sha_adversarial_large_input() {
        let big = std::iter::repeat("abcdefghijklmnopqrstuvwxyz")
            .take(1_048_576 / 26)
            .collect::<String>();
        let hash = sha(&big);
        assert_eq!(hash.len(), 64);
        assert!(hash.chars().all(|c| c.is_ascii_hexdigit()));
    }
}
