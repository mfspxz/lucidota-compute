# Burn execution exec-537b707c291e

- ts: 2026-10-08T21:06:21Z
- lane: nvidia
- task_id: task-7c9665af37c1
- kind: testgen_rs (round 14)
- objective: generate 6 unit tests for sha_hex in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 164aa34395c68121
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 22091
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-537b707c291e"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-537b707c291e.txt

## Output excerpt

#[cfg(test)]
mod tests_sha_hex {
    use super::sha_hex;

    #[test]
    fn test_sha_hex_length_is_64() {
        let s = "test";
        let h = sha_hex(s);
        assert_eq!(h.len(), 64);
        assert!(h.chars().all(|c| c.is_ascii_hexdigit()));
    }

    #[test]
    fn test_sha_hex_deterministic() {
        let s = "hello world";
        let h1 = sha_hex(s);
        let h2 = sha_hex(s);
        assert_eq!(h1, h2);
    }

    #[test]
    fn test_sha_hex_avalanche() {
        let s1 = "abc";
        let s2 = "abd"; // one‑character change
        let h1 = sha_hex(s1);
        let h2 = sha_hex(s2);
        assert_ne!(h1, h2);
    }

    #[test]
    fn test_sha_hex_not_identity() {
        let s = "notempty";
        let h = sha_hex(s);
        assert_ne!(h, s);
    }

    #[test]
    fn test_sha_hex_not_empty_for_nonempty_input() {
        let s = "x";
        let h = sha_hex(s);
        assert_ne!(h, "");
    }

    #[test]
    fn test_sha_hex_resists_hostile_input() {
        // Hostile‑looking input: embedded nuls, Unicode, repetition
        let s = "\0\0\0😀😀😀";
        let h = sha_hex(s);
        assert_eq!(h.len(), 64);
        assert!(h.chars().all(|c| c.is_ascii_hexdigit()));
    }
}
