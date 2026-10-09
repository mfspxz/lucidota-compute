# Burn execution exec-736d2d7c6592

- ts: 2026-10-08T21:09:02Z
- lane: nvidia
- task_id: task-b53251e57056
- kind: testgen_rs (round 15)
- objective: generate 6 unit tests for sha in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: df694c65983af954
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18811
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-736d2d7c6592"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-736d2d7c6592.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_sha {
    use super::sha;

    #[test]
    fn test_sha_empty() {
        assert_eq!(sha(""), "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855");
    }

    #[test]
    fn test_sha_simple() {
        assert_eq!(sha("abc"), "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad");
    }

    #[test]
    fn test_sha_unicode() {
        let s = "🦀 rust";
        let hash = sha(s);
        assert_eq!(hash.len(), 64);
        assert!(hash.chars().all(|c| c.is_ascii_hexdigit()));
    }

    #[test]
    fn test_sha_long_input() {
        let s = vec![b'a'; 1_000_000].into_iter().map(|b| b as char).collect::<String>();
        let hash = sha(s);
        assert_eq!(hash.len(), 64);
        assert!(hash.chars().all(|c| c.is_ascii_hexdigit()));
    }

    #[test]
    fn test_sha_deterministic() {
        let s = "test determinism";
        let h1 = sha(s);
        let h2 = sha(s);
        assert_eq!(h1, h2);
    }

    #[test]
    fn test_sha_adversarial() {
        let hostile = vec![0u8; 10_000].into_iter().map(|b| b as char).collect::<String>();
        let hash = sha(hostile);
        assert_eq!(hash.len(), 64);
        assert!(hash.chars().all(|c| c.is_ascii_hexdigit()));
    }
}
```
