# Burn execution exec-dde3e3f98458

- ts: 2026-10-08T20:52:40Z
- lane: nvidia
- task_id: task-c0a88fc63cad
- kind: testgen_rs (round 10)
- objective: generate 6 unit tests for sha in probe.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: edac2213d6c6dbb5
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21509
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-dde3e3f98458"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-dde3e3f98458.txt

## Output excerpt

#[cfg(test)]
mod tests_sha {
    use super::sha;

    #[test]
    fn test_sha_empty_string() {
        assert_eq!(
            sha(""),
            "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
        );
    }

    #[test]
    fn test_sha_simple_input() {
        assert_eq!(
            sha("hello"),
            "2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824"
        );
    }

    #[test]
    fn test_sha_boundary_full_ascii() {
        let ascii: String = (0u8..=127).map(|b| b as char).collect();
        let hash = sha(&ascii);
        assert_eq!(hash.len(), 64);
        assert_eq!(sha(&ascii), hash); // deterministic
    }

    #[test]
    fn test_sha_error_path_very_long_input() {
        let huge = vec!['z'; 5_000_000].into_iter().collect::<String>();
        let hash = sha(&huge);
        assert_eq!(hash.len(), 64);
        assert!(hash.chars().all(|c| c.is_ascii_hexdigit()));
    }

    #[test]
    fn test_sha_error_path_embedded_null() {
        // Strings may contain null bytes as UTF-8 code point U+0000
        let s = std::str::from_utf8(&[0u8, 42, 0, 255]).unwrap();
        let hash = sha(s);
        assert_eq!(hash.len(), 64);
        assert_eq!(sha(s), hash);
    }

    #[test]
    fn test_sha_adversarial_invalid_utf8() {
        // Hostile caller may hand us a &str that is not valid UTF-8
        // via from_utf8_unchecked; the function should still hash the raw bytes.
        let bytes = [0xFE, 0xFF, 0x00, 0x7F];
        // SAFETY: intentionally creating invalid UTF-8 for adversarial test
        let s = unsafe { std::str::from_utf8_unchecked(&bytes) };
        let hash = sha(s);
        assert_eq!(hash.len(), 64);
        // Ensure output is lower‑case hex
        assert!(hash.chars().all(|c| c.is_ascii_hexdigit()));
        // Same input yields same output
        assert_eq!(sha(s), hash);
    }
}
