# Burn execution exec-a376027e214c

- ts: 2026-10-08T20:59:16Z
- lane: nvidia
- task_id: task-60b0db9a01fd
- kind: testgen_rs (round 12)
- objective: generate 6 unit tests for sha in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 726c9995df5b3362
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 24013
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-a376027e214c"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-a376027e214c.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_sha {
    use super::sha;

    #[test]
    fn test_sha_empty() {
        let expected = "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855";
        assert_eq!(sha(""), expected);
    }

    #[test]
    fn test_sha_single_ascii() {
        let expected = "ca978112ca1bbdcafac231b39a23dc4da786eff8147c4e72b9807785afee48bb"; // SHA256 of "a"
        assert_eq!(sha("a"), expected);
    }

    #[test]
    fn test_sha_unicode() {
        let input = "😀";
        let output = sha(input);
        assert_eq!(output.len(), 64);
        assert!(output.chars().all(|c| c.is_ascii_hexdigit()));
    }

    #[test]
    fn test_sha_boundary_large_input() {
        let big = vec!['a'; 1_000_000].into_iter().collect::<String>();
        let out = sha(&big);
        assert
