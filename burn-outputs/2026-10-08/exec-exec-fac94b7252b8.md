# Burn execution exec-fac94b7252b8

- ts: 2026-10-08T20:48:30Z
- lane: nvidia
- task_id: task-f136075ed605
- kind: testgen_rs (round 9)
- objective: generate 6 unit tests for read_key in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 850c67d19693d629
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 12199
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-fac94b7252b8"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-fac94b7252b8.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_read_key {
    use super::*;
    use std::env;
    use std::fs;
    use std::io::Write;
    use std::path::PathBuf;

    fn with_key_file<F>(content: &str, f: F)
    where
        F: FnOnce(PathBuf),
    {
        let dir = env::temp_dir();
        let file_path = dir.join(format!("test_key_{}.txt", rand::random::<u64>()));
        {
            let mut f = fs::File::create(&file_path).expect("create temp file");
            f.write_all(content.as_bytes())
                .expect("write to temp file");
        }
        env::set_var("SIG_KEY_PATH", file_path.to_str().unwrap());
        f(file_path);
        // cleanup
        let _ = fs::remove_file(&file_path);
        env::remove_var("SIG_KEY_PATH");
    }

    #[test]
    fn test_read_key_valid_key() {
        // 32 bytes of zero -> 64 hex chars "00...". 
        let key_hex = "00".repeat(32);
        with_key_file(&key_hex, |_path| {
            let k = read_key().expect("should read valid key");
            assert_eq!(k, [0u8; 32]);
        });
    }

    #[test]
    fn test_read_key_valid_key_with_whitespace() {
        let key_hex = "ff".repeat(32);
        let content = format!("  \n{}\t\r\n", key_hex);
        with_key_file(&content, |_path| {
            let k = read_key().expect("should read valid key");
            assert_eq!(k, [255u8; 32]);
        });
    }

    #[test]
    fn test_read_key_boundary_all_ff() {
        let key_hex = "ff".repeat(32);
        with_key_file(&key_hex, |_path| {
            let k = read_key().expect("should read valid key");
            assert_eq!(k, [255u8; 32]);
        });
    }

    #[test]
    fn test_read_key_error_missing_file() {
        env::set_var("SIG_KEY_PATH", "/non/existent/path/key.txt");
        let err = read_key().expect_err("should fail when file missing");
        assert_eq!(err, "envelope: authority key unavailable — cannot mint or authenticate envelopes");
        env::remove_var("SIG_KEY_PATH");
    }

    #[test]
    fn test_read_key_error_wrong_length() {
        let key_hex = "ab".repeat(31); // 62 hex chars -> 31 bytes
        with_key_file(&key_hex, |_path| {
            let err = read_key().expect_err("should fail on wrong length");
            assert_eq!(err, "envelope: authority key malformed (want 64 hex chars)");
        });
    }

    #[test]
    fn test_read_key_adversarial_embedded_whitespace() {
        // Hex chars with a space in the middle -> fails hex check
        let mut key_hex = "00".repeat(31);
        key_hex.push('0');
        let content = format!("{} {}", &key_hex[..32], &key_hex[32..]); // insert space
        with_key_file(&content, |_path| {
            let err = read_key().expect_err("should fail on embedded whitespace");
            assert_eq!(err, "envelope: authority key malformed (want 64 hex chars)");
        });
    }
}
```
