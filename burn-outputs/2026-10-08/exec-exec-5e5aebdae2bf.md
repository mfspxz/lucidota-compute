# Burn execution exec-5e5aebdae2bf

- ts: 2026-10-08T20:23:33Z
- lane: nvidia
- task_id: task-d76e508dbda3
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for sha in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 418e6f2f461f153d
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18049
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-5e5aebdae2bf"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-5e5aebdae2bf.txt

## Output excerpt

#[cfg(test)]
mod tests_sha {
    use super::sha;

    #[test]
    fn test_sha_empty() {
        let h = sha("");
        assert_eq!(h.len(), 64);
        assert_eq!(h, "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855");
    }

    #[test]
    fn test_sha_single_ascii() {
        let h = sha("a");
        assert_eq!(h.len(), 64);
        assert_eq!(h, "ca978112ca1bbdcafac231b39a23dc4da786eff8147c4e72b9807785afee48bb");
    }

    #[test]
    fn test_sha_unicode() {
        let h = sha("🦀");
        assert_eq!(h.len(), 64);
        let h2 = sha("🦀");
        assert_eq!(h, h2);
    }

    #[test]
    fn test_sha_output_length_always_64() {
        let s = "The quick brown fox jumps over the lazy dog";
        let h = sha(s);
        assert_eq!(h.len(), 64);
    }

    #[test]
    fn test_sha_deterministic() {
        let inputs = ["", "hello", "hello world", "🦀rust🦀"];
        for &inp in &inputs {
            let h1 = sha(inp);
            let h2 = sha(inp);
            assert_eq!(h1, h2);
        }
    }

    #[test]
    fn test_sha_adversarial_large_input() {
        let s = "a".repeat(1_024 * 1_024);
        let h = sha(s);
        assert_eq!(h.len(), 64);
        let h2 = sha(s);
        assert_eq!(h, h2);
    }
}
