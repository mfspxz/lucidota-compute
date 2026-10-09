# Burn execution exec-32ad2eb07292

- ts: 2026-10-08T20:15:41Z
- lane: nvidia
- task_id: task-5c2164242bf3
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for read_key in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: d7daa22549564d52
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 53271
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-32ad2eb07292"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-32ad2eb07292.txt

## Output excerpt

#[cfg(test)]
mod tests_read_key {
    use super::*;
    use std::fs;
    use std::io::Write;

    fn with_key_file<F>(content: &str, mut f: F)
    where
        F: FnMut() -> Result<(), String>,
    {
        let path = sig_key_path();
        if let Some(parent) = path.parent() {
            let _ = fs::create_dir_all(parent);
        }
        let mut file = fs::File::create(&path).expect("create key file");
        file.write_all(content.as_bytes()).expect("write key file");
        let _ = f();
        let _ = fs::remove_file(&path);
    }

    #[test]
    fn read_key_happy_path_all_zeros() {
        let hex = "0000000000000000000000000000000000000000000000000000000000000000";
        with_key_file(hex, || {
            let k = read_key().expect("should succeed");
            let mut expected = [0u8; 32];
            assert_eq!(k, expected);
            Ok(())
        });
    }

    #[test]
    fn read_key_happy_path_mixed_case() {
        let hex = "00112233445566778899aabbccddeeff00112233445566778899aabbccddeeff";
        with_key_file(hex, || {
            let k = read_key().expect("should succeed");
            let mut expected = [0u8; 32];
            for i in 0..32 {
                expected[i] =
                    u8::from_str_radix(&hex[2 * i..2 * i + 2], 16).expect("valid hex");
            }
            assert_eq!(k, expected);
            Ok(())
        });
    }

    #[test]
    fn read_key_boundary_max_hex() {
        let hex = "ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff";
        with_key_file(hex, || {
            let k = read_key().expect("should succeed");
            let mut expected = [0u8; 32];
            for i in 0..32 {
                expected[i] = u8::from_str_radix(&hex[2 * i..2 * i + 2], 16).expect("valid hex");
            }
            assert_eq!(k, expected);
            Ok(())
        });
    }

    #[test]
    fn read_key_error_missing_file() {
        // Ensure no file exists at the expected path
        let path = sig_key_path();
        let _ = fs::remove_file(&path);
        let err = read_key().unwrap_err();
        assert!(err.contains("authority key unavailable"));
    }

    #[test]
    fn read_key_error_wrong_length() {
        let hex = "00112233445566778899aabbccddeeff00112233445566778899aabbccddeef"; // 63 chars
        with_key_file(hex, || {
            let err = read_key().unwrap_err();
            assert!(err.contains("authority key malformed (want 64 hex chars)"));
            Ok(())
        });
    }

    #[test]
    fn read_key_error_non_hex() {
        let hex = "00112233445566778899aabbccddeeff00112233445566778899aabbccddegg"; // contains 'g'
        with_key_file(hex, || {
            let err = read_key().unwrap_err();
            assert!(err.contains("authority key malformed"));
            Ok(())
        });
    }

    #[test]
    fn read_key_adversarial_extra_whitespace_and_garbage() {
        // File contains valid 64 hex, then newline, then garbage.
        let 
