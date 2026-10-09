# Burn execution exec-b34877ff3082

- ts: 2026-10-08T20:38:51Z
- lane: nvidia
- task_id: task-f56199914766
- kind: testgen_rs (round 6)
- objective: generate 6 unit tests for read_key in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 2d690f3b252a1996
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14701
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-b34877ff3082"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-b34877ff3082.txt

## Output excerpt

#[cfg(test)]
mod tests_read_key {
    use super::{read_key, sig_key_path, unhex};
    use std::fs;
    use std::env;

    fn with_key_file<F>(contents: &str, f: F) -> Result<[u8; 32], String>
    where
        F: FnOnce() -> Result<[u8; 32], String>,
    {
        let path = sig_key_path();
        if let Some(parent) = path.parent() {
            let _ = fs::create_dir_all(parent);
        }
        let _ = fs::write(&path, contents);
        let result = read_key();
        let _ = fs::remove_file(&path);
        result
    }

    #[test]
    fn test_valid_key_all_zero() {
        let key_hex = "0".repeat(64);
        let res = with_key_file(&key_hex, || Ok(()));
        assert!(res.is_ok());
        let k = res.unwrap();
        assert_eq!(k, [0u8; 32]);
    }

    #[test]
    fn test_valid_key_all_f() {
        let key_hex = "f".repeat(64);
        let res = with_key_file(&key_hex, || Ok(()));
        assert!(res.is_ok());
        let k = res.unwrap();
        assert_eq!(k, [0xff; 32]);
    }

    #[test]
    fn test_valid_key_mixed() {
        let key_hex = "0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef";
        let res = with_key_file(&key_hex, || Ok(()));
        assert!(res.is_ok());
        let k = res.unwrap();
        let expected = unhex(&key_hex)
            .expect("valid hex")
            .try_into()
            .expect("32 bytes");
        assert_eq!(k, expected);
    }

    #[test]
    fn test_missing_file() {
        let path = sig_key_path();
        let _ = fs::remove_file(&path);
        let res = read_key();
        assert!(res.is_err());
        assert_eq!(
            res.unwrap_err(),
            "envelope: authority key unavailable — cannot mint or authenticate envelopes"
        );
    }

    #[test]
    fn test_wrong_length() {
        let key_hex = "0".repeat(63);
        let res = with_key_file(&key_hex, || Ok(()));
        assert!(res.is_err());
        assert_eq!(
            res.unwrap_err(),
            "envelope: authority key malformed (want 64 hex chars)"
        );
    }

    #[test]
    fn test_adversarial_non_hex_and_whitespace() {
        let contents = "00 11 22 33 44 55 66 77 88 99 aa bb cc dd ee ff 00 11 22 33 44 55 66 77 88 99 aa bb cc dd ee ff";
        let res = with_key_file(contents, || Ok(()));
        assert!(res.is_err());
        let err = res.unwrap_err();
        assert!(err.contains("envelope: authority key malformed"));
    }
}
