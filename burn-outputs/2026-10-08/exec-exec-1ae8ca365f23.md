# Burn execution exec-1ae8ca365f23

- ts: 2026-10-08T20:33:14Z
- lane: nvidia
- task_id: task-29512004a57e
- kind: testgen_rs (round 4)
- objective: generate 6 unit tests for sha in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 83bd11fdf970495f
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19087
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-1ae8ca365f23"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-1ae8ca365f23.txt

## Output excerpt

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
    fn test_sha_boundary_long() {
        let s = "a".repeat(1_000_000);
        use sha2::{Digest, Sha256};
        let expected = format!("{:02x}", Sha256::digest(s.as_bytes()));
        assert_eq!(sha(&s), expected);
    }

    #[test]
    fn test_sha_unicode() {
        let s = "🦀 rust 🚀";
        use sha2::{Digest, Sha256};
        let expected = format!("{:02x}", Sha256::digest(s.as_bytes()));
        assert_eq!(sha(&s), expected);
    }

    #[test]
    fn test_sha_null_bytes() {
        let s = "\0\0\0";
        use sha2::{Digest, Sha256};
        let expected = format!("{:02x}", Sha256::digest(s.as_bytes()));
        assert_eq!(sha(&s), expected);
    }

    #[test]
    fn test_sha_adversarial_large() {
        let s = "x".repeat(10_000_000);
        use sha2::{Digest, Sha256};
        let expected = format!("{:02x}", Sha256::digest(s.as_bytes()));
        assert_eq!(sha(&s), expected);
    }
}
