# Burn execution exec-89e3a0bfe4b8

- ts: 2026-10-08T20:12:43Z
- lane: nvidia
- task_id: task-0639b2980e56
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for sha in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 2df515187db661a9
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21353
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-89e3a0bfe4b8"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-89e3a0bfe4b8.txt

## Output excerpt

#[cfg(test)]
mod tests_sha {
    use super::sha;
    use sha2::{Digest, Sha256};

    fn expected_hash(s: &str) -> String {
        Sha256::digest(s.as_bytes())
            .iter()
            .map(|b| format!("{:02x}", b))
            .collect()
    }

    #[test]
    fn sha_empty_string() {
        assert_eq!(sha(""), expected_hash(""));
    }

    #[test]
    fn sha_ascii_input() {
        assert_eq!(sha("hello"), expected_hash("hello"));
    }

    #[test]
    fn sha_unicode_input() {
        assert_eq!(sha("🦀"), expected_hash("🦀"));
    }

    #[test]
    fn sha_does_not_panic_on_embedded_null() {
        let s = "foo\0bar";
        let result = std::panic::catch_unwind(|| sha(s));
        assert!(result.is_ok());
    }

    #[test]
    fn sha_output_is_always_64_hex_chars() {
        let hash = sha("test-input");
        assert_eq!(hash.len(), 64);
        assert!(hash.chars().all(|c| c.is_ascii_hexdigit()));
    }

    #[test]
    fn sha_adversarial_large_input() {
        let big = vec![b'x'; 5 * 1024 * 1024]; // 5 MiB
        let s = String::from_utf8(big).expect("valid UTF-8");
        let hash = sha(&s);
        assert_eq!(hash.len(), 64);
        assert_eq!(hash, expected_hash(&s));
    }
}
