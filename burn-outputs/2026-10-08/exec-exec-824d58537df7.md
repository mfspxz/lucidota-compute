# Burn execution exec-824d58537df7

- ts: 2026-10-08T20:49:27Z
- lane: nvidia
- task_id: task-498be0403fea
- kind: testgen_rs (round 9)
- objective: generate 6 unit tests for sha in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: aa4b7d47af695ba2
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21371
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-824d58537df7"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-824d58537df7.txt

## Output excerpt

#[cfg(test)]
mod tests_sha {
    use super::sha;

    #[test]
    fn test_sha_empty() {
        let hash = sha("");
        assert_eq!(
            hash,
            "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
        );
        assert_eq!(hash.len(), 64);
    }

    #[test]
    fn test_sha_single_char() {
        let hash = sha("a");
        assert_eq!(
            hash,
            "ca978112ca1bbdcafac231b39a23dc4da786eff8147c4e72b9807785afee48bb"
        );
        assert_eq!(hash.len(), 64);
    }

    #[test]
    fn test_sha_hello_world() {
        let hash = sha("hello world");
        assert_eq!(
            hash,
            "b94d27b9934d3e08a52e52d7da7dabfac484efe37a5380ee9088f7ace2efcde9"
        );
        assert_eq!(hash.len(), 64);
    }

    #[test]
    fn test_sha_large_input() {
        let big = vec![0u8; 1_000_000];
        let s = std::str::from_utf8(&big).expect("null bytes are valid UTF-8");
        let hash = sha(s);
        assert_eq!(hash.len(), 64);
    }

    #[test]
    fn test_sha_embedded_null() {
        let s = "foo\0bar";
        let hash = sha(s);
        assert_eq!(hash.len(), 64);
    }

    #[test]
    fn test_sha_adversarial_unicode() {
        let snow = "☃".repeat(10_000);
        let hash = sha(snow);
        assert_eq!(hash.len(), 64);
    }
}
