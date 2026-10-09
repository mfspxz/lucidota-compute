# Burn execution exec-6080ecb1ccca

- ts: 2026-10-08T20:29:29Z
- lane: nvidia
- task_id: task-39c5281c2f26
- kind: testgen_rs (round 3)
- objective: generate 6 unit tests for read_key in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: e6f3c25c31aaeed0
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 34974
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-6080ecb1ccca"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-6080ecb1ccca.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_read_key {
    use super::{read_key, sig_key_path, unhex};
    use std::fs;
    use std::io::Write;

    fn setup_key_file(contents: &str) {
        let path = sig_key_path();
        if let Some(parent) = path.parent() {
            let _ = fs::create_dir_all(parent);
        }
        let mut file = fs::File::create(&path).expect("create key file");
        file.write_all(contents.as_bytes()).expect("write key file");
    }

    fn teardown_key_file() {
        let _ = fs::remove_file(sig_key_path());
    }

    #[test]
    fn read_key_valid_hex_all_zero() {
        setup_key_file("0000000000000000000000000000000000000000000000000000000000000000");
        let key = read_key().expect("should read key");
        assert_eq!(key, [0u8; 32]);
        teardown_key_file();
    }

    #[test]
    fn read_key_valid_hex_all_f() {
        setup_key_file("ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff");
        let key = read_key().expect("should read key");
        assert_eq!(key, [255u8; 32]);
        teardown_key_file();
    }

    #[test]
    fn read_key_valid_hex_mixed_case() {
        setup_key_file("deadbeefdeadbeefdeadbeefdeadbeefdeadbeefdeadbeefdeadbeefdeadbeef");
        let key = read_key().expect("should read key");
        let expected_vec = unhex("deadbeefdeadbeefdeadbeefdeadbeefdeadbeefdeadbeefdeadbeefdeadbeef")
            .expect("valid hex");
        let mut expected = [0u8; 32];
        expected.copy_from_slice(&expected_vec);
        assert_eq!(key, expected);
        teardown_key_file();
    }

    #[test]
    fn read_key_error_missing_file() {
        let _ = fs::remove_file(sig_key_path());
        let err = read_key().expect_err("should fail");
        assert_eq!(err, "envelope: authority key unavailable — cannot mint or authenticate envelopes");
    }

    #[test
