# Burn execution exec-8a526c72bb9a

- ts: 2026-10-08T20:11:57Z
- lane: nvidia
- task_id: task-653b43890b05
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for read_key in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 11669270a8f74a02
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 22101
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-8a526c72bb9a"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-8a526c72bb9a.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_read_key {
    use std::env;
    use std::fs;
    use std::path::PathBuf;
    use tempfile::TempDir;

    /// Sets the environment variable that `sig_key_path()` reads from,
    /// creates a temporary file with the given contents, and runs the closure.
    fn with_key_file<F>(contents: &str, mut f: F)
    where
        F: FnMut(),
    {
        let dir = TempDir::new().expect("failed to create temp dir");
        let key_path = dir.path().join("authority.key");
        fs::write(&key_path, contents).expect("failed to write key file");
        // Assume `sig_key_path()` obeys the SIG_KEY_PATH environment variable.
        env::set_var("SIG_KEY_PATH", key_path.to_str().expect("path not UTF-8"));
        f();
        // Clean up: remove the env var to avoid leaking state.
        env::remove_var("SIG_KEY_PATH");
        // `dir` is deleted when it goes out of scope.
    }

    #[test]
    fn read_key_happy_lowercase_hex() {
        with_key_file("00112233445566778899aabbccddeeff00112233445566778899aabbccddeeff", || {
            let key = read_key().expect("valid key should be read");
            let expected = [
                0x00, 0x11, 0x22, 0x33, 0x44, 0x55, 0x66, 0x77,
                0x88, 0x99, 0xaa, 0xbb, 0xcc, 0xdd, 0xee, 0xff,
                0x00, 0x11, 0x22, 0x33, 0x44, 0x55, 0x66, 0x77,
                0x88, 0x99, 0xaa, 0xbb, 0xcc, 0xdd, 0xee, 0xff,
            ];
            assert_eq!(key, expected);
        });
    }

    #[test]
    fn read_key_happy_uppercase_hex() {
        with_key_file("AABBCCDDEEFF00112233445566778899AABBCCDDEEFF00112233445566778899", || {
            let key = read_key().expect("valid key should be read");
            let expected = [
                0xaa, 0xbb, 0xcc, 0xdd, 0xee, 0xff, 0x00, 0x11,
                0x22, 0x33, 0x44, 0x55, 0x66, 0x77, 0x88, 0x99,
                0xaa, 0xbb, 0xcc, 0xdd, 0xee, 0xff, 0x00, 0x11,
                0x22, 0x33, 0x44, 0x55, 0x66, 0x77, 0x88, 0x99,
            ];
            assert_eq!(key, expected);
        });
    }

    #[test]
    fn read_key_boundary_all_zeros() {
        with_key_file("0000000000000000000000000000000000000000000000000000000000000000", || {
            let key = read_key().expect("all-zero key should be read");
            let expected = [0u8; 32];
            assert_eq!(key, expected);
        });
    }

    #[test]
    fn read_key_error_missing_file() {
        // Point env var to a non‑existent path.
        let dir = TempDir::new().expect("failed to create temp dir");
        let missing_path = dir.path().join("does_not_exist.key");
        env::set_var("SIG_KEY_PATH", missing_path.to_str().expect("path not UTF-8"));
        let err = read_key().expect_err("missing file should produce an error");
        assert_eq!(err, "envelope: authority key unavailable — cannot mint or authenticate envelopes");
        env::remove_var("SIG_KEY_PATH");
    }

    #[test]
    fn read_key_error_wrong_length() {
        with_key_
