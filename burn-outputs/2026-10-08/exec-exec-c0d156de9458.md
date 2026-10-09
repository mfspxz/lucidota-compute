# Burn execution exec-c0d156de9458

- ts: 2026-10-08T20:19:40Z
- lane: nvidia
- task_id: task-d5bb85f6d6f4
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for read_key in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: b4282da356fff439
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 25652
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-c0d156de9458"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-c0d156de9458.txt

## Output excerpt

#[cfg(test)]
mod tests_read_key {
    use super::*;
    use std::env;
    use std::fs;
    use std::path::{Path, PathBuf};

    fn with_key_file<F>(content: &str, f: F)
    where
        F: FnOnce(&Path) -> Result<[u8; 32], String>,
    {
        let tmp_dir = env::temp_dir();
        let key_path = tmp_dir.join("test_authority.key");
        fs::write(&key_path, content).expect("write key file");
        env::set_var("SIG_KEY_PATH", &key_path);
        let res = f(&key_path);
        let _ = fs::remove_file(&key_path);
        env::remove_var("SIG_KEY_PATH");
        res
    }

    #[test]
    fn happy_path_all_zeros() {
        let key = "0".repeat(64);
        let res = with_key_file(&key, |_| read_key());
        assert!(res.is_ok());
        let k = res.unwrap();
        assert_eq!(k, [0u8; 32]);
    }

    #[test]
    fn happy_path_all_ff() {
        let key = "f".repeat(64);
        let res = with_key_file(&key, |_| read_key());
        assert!(res.is_ok());
        let k = res.unwrap();
        assert_eq!(k, [0xffu8; 32]);
    }

    #[test]
    fn happy_path_mixed_case() {
        let key = "0123456789abcdefABCDEF0123456789abcdefABCDEF0123456789abcdef";
        let res = with_key_file(&key, |_| read_key());
        assert!(res.is_ok());
    }

    #[test]
    fn error_path_missing_file() {
        env::remove_var("SIG_KEY_PATH");
        let res = read_key();
        assert!(res.is_err());
        assert_eq!(res.unwrap_err(), "envelope: authority key unavailable — cannot mint or authenticate envelopes");
    }

    #[test]
    fn error_path_wrong_length() {
        let key = "00".repeat(31); // 62 chars
        let res = with_key_file(&key, |_| read_key());
        assert!(res.is_err());
        assert_eq!(res.unwrap_err(), "envelope: authority key malformed (want 64 hex chars)");
    }

    #[test]
    fn adversarial_non_hex_and_whitespace() {
        let mut key = String::with_capacity(66);
        key.push(' ');
        key.push_str(&"0".repeat(62));
        key.push('G'); // non‑hex
        key.push(' ');
        let res = with_key_file(&key, |_| read_key());
        assert!(res.is_err());
        let err = res.unwrap_err();
        assert!(err.contains("malformed"));
    }
}
