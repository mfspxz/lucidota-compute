# Burn execution exec-35ea7dd98d2d

- ts: 2026-10-08T20:46:08Z
- lane: nvidia
- task_id: task-86d94e0aed50
- kind: testgen_rs (round 8)
- objective: generate 6 unit tests for sha in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: cb04a5e1cac4294f
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 16931
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-35ea7dd98d2d"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-35ea7dd98d2d.txt

## Output excerpt

#[cfg(test)]
mod tests_sha {
    use super::sha;
    use sha2::{Digest, Sha256};

    fn expected_sha(s: &str) -> String {
        Sha256::digest(s.as_bytes())
            .iter()
            .map(|b| format!("{:02x}", b))
            .collect()
    }

    #[test]
    fn test_sha_empty() {
        assert_eq!(sha(""), expected_sha(""));
    }

    #[test]
    fn test_sha_single_char() {
        assert_eq!(sha("a"), expected_sha("a"));
    }

    #[test]
    fn test_sha_boundary_long() {
        let s = "a".repeat(1024);
        assert_eq!(sha(&s), expected_sha(&s));
    }

    #[test]
    fn test_sha_large_input_no_panic() {
        let s = "x".repeat(1_000_000);
        let hash = sha(&s);
        assert_eq!(hash.len(), 64);
        assert_eq!(hash, expected_sha(&s));
    }

    #[test]
    fn test_sha_unicode() {
        let s = "🦀rust🦀";
        assert_eq!(sha(s), expected_sha(s));
    }

    #[test]
    fn test_sha_adversarial_repeated_pattern() {
        let pattern = "0123456789abcdef";
        let s = pattern.repeat(10_000);
        assert_eq!(sha(&s), expected_sha(&s));
    }
}
