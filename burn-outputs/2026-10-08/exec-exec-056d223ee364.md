# Burn execution exec-056d223ee364

- ts: 2026-10-08T20:26:05Z
- lane: nvidia
- task_id: task-ee8802c35e01
- kind: testgen_rs (round 2)
- objective: generate 6 unit tests for read_key in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: beb6b878689156ef
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 24377
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-056d223ee364"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-056d223ee364.txt

## Output excerpt

Internal reasoning: plan 6 tests for read_key: happy path (valid hex, trimmed whitespace, case-insensitive), boundary (exact 64 hex, all zeros, max/min values), error (missing file, wrong length, non-hex), adversarial (embedded non-hex despite length 64). Use helpers to create temp file at sig_key_path, compare with unhex. Ensure only std and crate items.

[BEGIN DELIVERABLE]
#[cfg(test)]
mod tests_read_key {
    use super::*;
    use std::fs;
    use std::io::{self, Write};

    /// Creates a file at the path returned by `sig_key_path()` containing `data`,
    /// runs the test callback, and cleans up the file afterwards.
    fn with_key_file<F>(data: &str, mut f: F) -> io::Result<()>
    where
        F: FnMut() -> io::Result<()>,
    {
        let path = sig_key_path();
        if let Some(parent) = path.parent() {
            fs::create_dir_all(parent)?;
        }
        let mut file = fs::File::create(&path)?;
        file.write_all(data.as_bytes())?;
        let res = f();
        let _ = fs::remove_file(&path); // ignore cleanup errors
        res
    }

    #[test]
    fn read_key_valid_hex_lowercase() {
        let key_hex = "00112233445566778899aabbccddeeff00112233445566778899aabbccddeeff";
        with_key_file(key_hex, || {
            let key = read_key().expect("should read valid key");
            let expected = unhex(key_hex)
                .expect("valid hex")
                .try_into()
                .expect("32 bytes");
            assert_eq!(key, expected);
            Ok(())
        }).expect("test setup");
    }

    #[test]
    fn read_key_valid_hex_uppercase_and_whitespace() {
        let key_hex = "AABBCCDDEEFF00112233445566778899AABBCCDDEEFF00112233445566778899";
        let data = format!("  \n{}\r\n", key_hex); // surrounding whitespace
        with_key_file(&data, || {
            let key = read_key().expect("should read trimmed key");
            let expected = unhex(key_hex)
                .expect("valid hex")
                .try_into()
                .expect("32 bytes");
            assert_eq!(key, expected);
            Ok(())
        }).expect("test setup");
    }

    #[test]
    fn read_key_boundary_all_zeros() {
        let key_hex = "0000000000000000000000000000000000000000000000000000000000000000";
        with_key_file(key_hex, || {
            let key = read_key().expect("should read zero key");
            assert_eq!(key, [0u8; 32]);
            Ok(())
        }).expect("test setup");
    }

    #[test]
    fn read_key_error_missing_file() {
        // Ensure no file exists at the expected path
        let path = sig_key_path();
        let _ = fs::remove_file(&path); // ignore if absent
        let err = read_key().expect_err("should fail when key file missing");
        assert!(err.contains("authority key unavailable"));
    }

    #[test]
    fn read_key_error_wrong_length() {
        let bad_hex = "deadbeef"; // too short
        with_key_file(bad_hex, || {
            let err = read_key().expe
