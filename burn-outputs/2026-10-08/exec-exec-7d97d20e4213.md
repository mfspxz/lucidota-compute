# Burn execution exec-7d97d20e4213

- ts: 2026-10-08T20:51:52Z
- lane: nvidia
- task_id: task-07a0b917ff63
- kind: testgen_rs (round 10)
- objective: generate 6 unit tests for read_key in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: ed80982cf54d8aed
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19785
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-7d97d20e4213"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-7d97d20e4213.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_read_key {
    use super::*;
    use std::env;
    use std::fs;
    use std::path::{Path, PathBuf};

    fn with_temp_dir<F>(mut f: F)
    where
        F: FnMut(&Path) -> Result<(), String>,
    {
        let base = env::temp_dir();
        let dir = base.join(format!("test_read_key_{}", std::process::id()));
        if let Err(e) = fs::create_dir_all(&dir) {
            panic!("failed to create temp dir: {}", e);
        }
        let _guard = env::set_current_dir(&dir).map_err(|e| e.to_string());
        let res = f(&dir);
        // ignore cleanup errors; temp dir will be removed by OS later
        let _ = res;
    }

    fn valid_hex_key() -> String {
        "00".repeat(32) // 64 hex chars
    }

    #[test]
    fn test_read_key_valid_lowercase() {
        with_temp_dir(|dir| {
            let key_path = dir.join("authority.key");
            fs::write(&key_path, valid_hex_key())
                .map_err(|e| e.to_string())?;
            let got = read_key()?;
            assert_eq!(got, [0u8; 32]);
            Ok(())
        })
        .expect("test failed");
    }

    #[test]
    fn test_read_key_valid_uppercase() {
        with_temp_dir(|dir| {
            let key_path = dir.join("authority.key");
            let key = "FF".repeat(32);
            fs::write(&key_path, key).map_err(|e| e.to_string())?;
            let got = read_key()?;
            let expected = [255u8; 32];
            assert_eq!(got, expected);
            Ok(())
        })
        .expect("test failed");
    }

    #[test]
    fn test_read_key_valid_with_whitespace() {
        with_temp_dir(|dir| {
            let key_path = dir.join("authority.key");
            let content = format!("\n  {}\r\n", valid_hex_key());
            fs::write(&key_path, content).map_err(|e| e.to_string())?;
            let got = read_key()?;
            assert_eq!(got, [0u8; 32]);
            Ok(())
        })
        .expect("test failed");
    }

    #[test]
    fn test_read_key_error_missing_file() {
        with_temp_dir(|dir| {
            // Ensure the file does not exist
            let _ = fs::remove_file(dir.join("authority.key"));
            let err = read_key().expect_err("expected error");
            assert_eq!(
                err,
                "envelope: authority key unavailable — cannot mint or authenticate envelopes"
            );
            Ok(())
        })
        .expect("test failed");
    }

    #[test]
    fn test_read_key_error_wrong_length() {
        with_temp_dir(|dir| {
            let key_path = dir.join("authority.key");
            // 63 hex chars
            fs::write(&key_path, "0".repeat(63)).map_err(|e| e.to_string())?;
            let err = read_key().expect_err("expected error");
            assert_eq!(err, "envelope: authority key malformed (want 64 hex chars)");
            Ok(())
        })
        .expect("test failed");
    }

    #[test]
    fn test_read_key_error_non_hex() {
        with_temp_dir(|dir| {
  
