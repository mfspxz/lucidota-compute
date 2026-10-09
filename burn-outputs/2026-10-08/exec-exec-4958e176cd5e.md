# Burn execution exec-4958e176cd5e

- ts: 2026-10-08T20:32:44Z
- lane: nvidia
- task_id: task-fa02025f1a28
- kind: testgen_rs (round 4)
- objective: generate 6 unit tests for read_key in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 27367965c411b492
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 35347
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-4958e176cd5e"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-4958e176cd5e.txt

## Output excerpt

#[cfg(test)]
mod tests_read_key {
    use super::*;
    use std::env;
    use std::fs;
    use std::process;

    /// Helper that writes `content` to the file pointed to by `sig_key_path()`,
    /// runs `f`, and cleans up the file afterwards.
    fn with_key_file<F>(content: &str, mut f: F) -> Result<[u8; 32], String>
    where
        F: FnMut() -> Result<[u8; 32], String>,
    {
        // Determine the path the function will read.
        let path = sig_key_path();
        // Ensure parent directory exists.
        if let Some(parent) = path.parent() {
            let _ = fs::create_dir_all(parent);
        }
        // Write the test key.
        fs::write(&path, content).map_err(|e| e.to_string())?;
        // Run the test.
        let result = f();
        // Clean up.
        let _ = fs::remove_file(&path);
        result
    }

    #[test]
    fn read_key_happy_zero() {
        let content = "0000000000000000000000000000000000000000000000000000000000000000";
        let expected = [0u8; 32];
        let got = with_key_file(content, || read_key()).expect("read_key succeeded");
        assert_eq!(got, expected);
    }

    #[test]
    fn read_key_happy_all_ff() {
        let content = "ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff";
        let expected = [0xffu8; 32];
        let got = with_key_file(content, || read_key()).expect("read_key succeeded");
        assert_eq!(got, expected);
    }

    #[test]
    fn read_key_happy_pattern() {
        // 64 hex chars: 0-9a-f repeated.
        let content =
            "0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef";
        let expected = hex::decode(content).expect("valid hex");
        let mut arr = [0u8; 32];
        arr.copy_from_slice(&expected);
        let got = with_key_file(content, || read_key()).expect("read_key succeeded");
        assert_eq!(got, arr);
    }

    #[test]
    fn read_key_error_missing_file() {
        // Point to a non‑existent file.
        let bogus = env::temp_dir().join(format!("definitely_not_a_key_{}", process::id()));
        env::set_var("SIG_KEY_PATH", bogus.to_str().unwrap());
        let err = read_key().expect_err("read_key should fail");
        assert_eq!(
            err,
            "envelope: authority key unavailable — cannot mint or authenticate envelopes"
        );
    }

    #[test]
    fn read_key_error_wrong_length() {
        let content = "deadbeef"; // only 8 hex chars
        let err = with_key_file(content, || read_key()).expect_err("read_key should fail");
        assert_eq!(err, "envelope: authority key malformed (want 64 hex chars)");
    }

    #[test]
    fn read_key_adversarial_internal_space() {
        // Internal space causes length to stay 64 after trim but introduces a non‑hex char.
        let mut content = String::with_capacity(65);
        content.push('0');
        content.push('0');
        content.push(' ');
        // Fill the rest with '0' to reach 64 visible chars (including the 
