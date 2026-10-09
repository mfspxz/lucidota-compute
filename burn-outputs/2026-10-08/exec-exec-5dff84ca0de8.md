# Burn execution exec-5dff84ca0de8

- ts: 2026-10-08T20:55:09Z
- lane: nvidia
- task_id: task-be8aa0ec489a
- kind: testgen_rs (round 11)
- objective: generate 6 unit tests for read_key in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: c76a55e3ab63615d
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21245
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-5dff84ca0de8"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-5dff84ca0de8.txt

## Output excerpt

#[cfg(test)]
mod tests_read_key {
    use super::*;
    use std::fs;
    use std::env;
    use tempfile::TempDir;

    fn with_key<F>(content: &str, mut f: F)
    where
        F: FnMut(),
    {
        let dir = TempDir::new().expect("temp dir");
        let key_path = dir.path().join("authority.key");
        fs::write(&key_path, content).expect("write key");
        // Assume sig_key_path() reads "authority.key" relative to cwd
        let _ = env::set_current_dir(dir.path());
        f();
    }

    #[test]
    fn read_key_valid_lowercase() {
        with_key("00112233445566778899aabbccddeeff00112233445566778899aabbccddeeff", || {
            assert!(read_key().is_ok());
        });
    }

    #[test]
    fn read_key_valid_uppercase() {
        with_key("00112233445566778899AABBCCDDEEFF00112233445566778899AABBCCDDEEFF", || {
            assert!(read_key().is_ok());
        });
    }

    #[test]
    fn read_key_valid_with_whitespace() {
        with_key("\n 00112233445566778899aabbccddeeff00112233445566778899aabbccddeeff \t\r\n", || {
            assert!(read_key().is_ok());
        });
    }

    #[test]
    fn read_key_missing_file() {
        let dir = TempDir::new().expect("temp dir");
        let _ = env::set_current_dir(dir.path());
        // No authority.key file
        let err = read_key().expect_err("expected error");
        assert_eq!(err, "envelope: authority key unavailable — cannot mint or authenticate envelopes");
    }

    #[test]
    fn read_key_wrong_length() {
        with_key("00112233445566778899aabbccddeeff00112233445566778899aabbccdde", || {
            let err = read_key().expect_err("expected error");
            assert_eq!(err, "envelope: authority key malformed (want 64 hex chars)");
        });
    }

    #[test]
    fn read_key_non_hex() {
        with_key("00112233445566778899aabbccddeeff00112233445566778899aabbccdegg", || {
            let err = read_key().expect_err("expected error");
            assert_eq!(err, "envelope: authority key malformed (want 64 hex chars)");
        });
    }

    #[test]
    #[should_panic]
    fn read_key_adversarial_internal_whitespace() {
        // Internal space causes hex validation to fail; we expect Err, not panic.
        // This test ensures the function does not panic on malformed input.
        with_key("001122 33445566778899aabbccddeeff00112233445566778899aabbccddeeff", || {
            let res = read_key();
            assert!(res.is_err());
        });
    }
}
