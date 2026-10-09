# Burn execution exec-4bbf81b944bb

- ts: 2026-10-08T20:27:22Z
- lane: nvidia
- task_id: task-6e98f7236450
- kind: testgen_rs (round 2)
- objective: generate 6 unit tests for sha_hex in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 95fcbd81118ae568
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 22966
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-4bbf81b944bb"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-4bbf81b944bb.txt

## Output excerpt

#[cfg(test)]
mod tests_sha_hex {
    use super::*;
    use std::panic;

    #[test]
    fn test_sha_hex_empty() {
        assert_eq!(sha_hex(""), "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855");
    }

    #[test]
    fn test_sha_hex_single_char() {
        assert_eq!(sha_hex("a"), "ca978112ca1bbdcafac231b39a23dc4da786eff8147c4e72b9807785afee48bb");
    }

    #[test]
    fn test_sha_hex_unicode() {
        let out = sha_hex("🦀");
        assert_eq!(out.len(), 64);
        assert!(out.chars().all(|c| c.is_ascii_hexdigit()));
    }

    #[test]
    fn test_sha_hex_no_panic_long() {
        let big = vec!['a'; 1_000_000].into_iter().collect::<String>();
        let result = panic::catch_unwind(|| sha_hex(&big));
        assert!(result.is_ok());
        let hash = result.unwrap();
        assert_eq!(hash.len(), 64);
    }

    #[test]
    fn test_sha_hex_boundary_ascii() {
        let s = "z".repeat(255);
        let out = sha_hex(&s);
        assert_eq!(out.len(), 64);
        assert!(out.chars().all(|c| c.is_ascii_hexdigit()));
    }

    #[test]
    fn test_sha_hex_adversarial_hostile() {
        let hostile = " \n\r\t".repeat(10_000);
        let out = sha_hex(&hostile);
        assert_eq!(out.len(), 64);
        assert!(out.chars().all(|c| c.is_ascii_hexdigit()));
    }
}
