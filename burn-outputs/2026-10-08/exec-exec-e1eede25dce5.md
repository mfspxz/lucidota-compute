# Burn execution exec-e1eede25dce5

- ts: 2026-10-08T20:58:23Z
- lane: nvidia
- task_id: task-641805fc923f
- kind: testgen_rs (round 12)
- objective: generate 6 unit tests for read_key in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 86706b33b92bca0d
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19301
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-e1eede25dce5"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-e1eede25dce5.txt

## Output excerpt

#[cfg(test)]
mod tests_read_key {
    use super::*;
    use std::fs;
    use std::env;
    use std::time::{SystemTime, UNIX_EPOCH};

    fn with_key_file<F>(content: &str, mut f: F)
    where
        F: FnMut() -> Result<[u8; 32], String>,
    {
        let mut path = env::temp_dir();
        path.push(format!(
            "test_key_{}_{}",
            process::id(),
            SystemTime::now()
                .duration_since(UNIX_EPOCH)
                .unwrap()
                .as_nanos()
        ));
        fs::write(&path, content).expect("write");
        env::set_var("LUCIDOTA_AUTH_KEY_PATH", path.to_str().unwrap());
        let _ = f();
        let _ = fs::remove_file(&path);
    }

    #[test]
    fn read_key_valid_hex() {
        let key_hex = "00112233445566778899aabbccddeeff00112233445566778899aabbccddeeff";
        with_key_file(key_hex, || {
            let k = read_key()?;
            let expected = unhex(key_hex)
                .expect("valid hex")
                .try_into()
                .expect("32 bytes");
            assert_eq!(k, expected);
            Ok(())
        })
        .expect("should succeed");
    }

    #[test]
    fn read_key_all_zeros() {
        let key_hex = "0".repeat(64);
        with_key_file(&key_hex, || {
            let k = read_key()?;
            assert_eq!(k, [0u8; 32]);
            Ok(())
        })
        .expect("should succeed");
    }

    #[test]
    fn read_key_all_fs() {
        let key_hex = "f".repeat(64);
        with_key_file(&key_hex, || {
            let k = read_key()?;
            assert_eq!(k, [0xffu8; 32]);
            Ok(())
        })
        .expect("should succeed");
    }

    #[test]
    fn read_key_missing_file() {
        env::remove_var("LUCIDOTA_AUTH_KEY_PATH");
        env::set_var(
            "LUCIDOTA_AUTH_KEY_PATH",
            "/tmp/nonexistent_key_12345",
        );
        let err = read_key().expect_err("should fail");
        assert_eq!(
            err,
            "envelope: authority key unavailable — cannot mint or authenticate envelopes"
        );
    }

    #[test]
    fn read_key_wrong_length() {
        let key_hex = "deadbeef".repeat(7); // 56 chars
        with_key_file(key_hex, || {
            let err = read_key().expect_err("should fail");
            assert_eq!(
                err,
                "envelope: authority key malformed (want 64 hex chars)"
            );
            Ok(())
        })
        .expect("should succeed");
    }

    #[test]
    fn read_key_adversarial_whitespace_and_invalid() {
        let
