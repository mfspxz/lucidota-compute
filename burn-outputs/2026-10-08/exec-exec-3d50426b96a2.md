# Burn execution exec-3d50426b96a2

- ts: 2026-10-08T20:24:05Z
- lane: nvidia
- task_id: task-8c89cb3a5bdd
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for sha_hex in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 964d65ef3875cd80
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19757
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-3d50426b96a2"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-3d50426b96a2.txt

## Output excerpt

#[cfg(test)]
mod tests_sha_hex {
    use super::sha_hex;

    #[test]
    fn test_empty_string() {
        assert_eq!(
            sha_hex(""),
            "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
        );
    }

    #[test]
    fn test_ascii_input() {
        assert_eq!(
            sha_hex("abc"),
            "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
        );
    }

    #[test]
    fn test_unicode_input() {
        let s = "🦀rust"; // crab + rust
        let h = sha_hex(s);
        assert_eq!(h.len(), 64);
        assert!(h.chars().all(|c| c.is_ascii_hexdigit()));
    }

    #[test]
    fn test_input_with_newline() {
        let s = "line1\nline2\n";
        let h = sha_hex(s);
        assert_eq!(h.len(), 64);
        assert!(h.chars().all(|c| c.is_ascii_hexdigit()));
    }

    #[test]
    fn test_input_only_whitespace() {
        let s = "   \t\n  ";
        let h = sha_hex(s);
        assert_eq!(h.len(), 64);
        assert!(h.chars().all(|c| c.is_ascii_hexdigit()));
    }

    #[test]
    fn test_adversarial_large_input() {
        let s = std::iter::repeat('Z').take(10_000_000).collect::<String>();
        let h = sha_hex(s);
        assert_eq!(h.len(), 64);
        assert!(h.chars().all(|c| c.is_ascii_hexdigit()));
    }
}
