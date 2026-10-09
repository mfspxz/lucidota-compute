# Burn execution exec-eac65fe830a1

- ts: 2026-10-08T20:20:22Z
- lane: nvidia
- task_id: task-c08bf835cad9
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for sha in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 2f63c1f41515d89f
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 20454
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-eac65fe830a1"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-eac65fe830a1.txt

## Output excerpt

#[cfg(test)]
mod tests_sha {
    use super::sha;

    #[test]
    fn test_sha_empty_string() {
        let hash = sha("");
        assert_eq!(hash.len(), 64);
        assert_eq!(
            hash,
            "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
        );
    }

    #[test]
    fn test_sha_single_character() {
        let hash = sha("a");
        assert_eq!(hash.len(), 64);
        assert_eq!(
            hash,
            "ca978112ca1bbdcafac231b39a23dc4da786eff8147c4e72b9807785afee48bb"
        );
    }

    #[test]
    fn test_sha_long_input() {
        let input = "a".repeat(1_000_000);
        let hash = sha(&input);
        assert_eq!(hash.len(), 64);
        assert!(hash.chars().all(|c| c.is_ascii_hexdigit()));
    }

    #[test]
    fn test_sha_no_panic_on_unicode() {
        let s = "🦀 rust 🚀";
        let _ = std::panic::catch_unwind(|| sha(s));
        let hash = sha(s);
        assert_eq!(hash.len(), 64);
        assert!(hash.chars().all(|c| c.is_ascii_hexdigit()));
    }

    #[test]
    fn test_sha_deterministic() {
        let s = "hello world";
        let h1 = sha(s);
        let h2 = sha(s);
        assert_eq!(h1, h2);
    }

    #[test]
    fn test_sha_adversarial_large_allocation() {
        let mut s = String::with_capacity(10_000);
        for i in 0..10_000 {
            s.push(if i % 2 == 0 { 'a' } else { 'b' });
        }
        let hash = sha(&s);
        assert_eq!(hash.len(), 64);
        assert!(hash.chars().all(|c| c.is_ascii_hexdigit()));
    }
}
