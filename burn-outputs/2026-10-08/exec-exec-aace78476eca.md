# Burn execution exec-aace78476eca

- ts: 2026-10-08T20:55:56Z
- lane: nvidia
- task_id: task-bd4dcd1d01e8
- kind: testgen_rs (round 11)
- objective: generate 6 unit tests for sha in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 01c53a223605227a
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18490
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-aace78476eca"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-aace78476eca.txt

## Output excerpt

#[cfg(test)]
mod tests_sha {
    use super::sha;
    use std::panic::catch_unwind;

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
        let expected = format!("{:02x}", Sha256::digest(s.as_bytes()).to_vec());
        assert_eq!(sha(&s), expected);
    }

    #[test]
    fn test_sha_no_panic_on_large_input() {
        let s = "x".repeat(10_000_000); // 10 MB
        let result = catch_unwind(|| sha(&s));
        assert!(result.is_ok());
    }

    #[test]
    fn test_sha_no_panic_on_many_iterations() {
        let result = catch_unwind(|| {
            for _ in 0..10_000 {
                let _ = sha("test");
            }
        });
        assert!(result.is_ok());
    }

    #[test]
    fn test_sha_adversarial_null_and_unicode() {
        let s = "\0🦀\0rust\0";
        use sha2::{Digest, Sha256};
        let expected = format!("{:02x}", Sha256::digest(s.as_bytes()).to_vec());
        assert_eq!(sha(&s), expected);
    }
}
