# Burn execution exec-f3f4e0c672e0

- ts: 2026-10-08T20:35:35Z
- lane: nvidia
- task_id: task-1ddafa1f88d5
- kind: testgen_rs (round 5)
- objective: generate 6 unit tests for sig_key_path in envelope.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 161b70edaf9d93ce
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15260
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-f3f4e0c672e0"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-f3f4e0c672e0.txt

## Output excerpt

**Internal reasoning (≈130 tokens):**  
We need six tests for `sig_key_path`: three happy/boundary (env var set non‑empty, empty, unset), two error paths (invalid UTF‑8 env var, var set but fallback due to empty after trimming), and one adversarial test (extremely long or hostile path). Each test will set/unset `PL_SIG_KEY` via `std::env`, call the function, and assert the returned `PathBuf`. No extra crates are needed; we use only `std` and the function under test.

```rust
#[cfg(test)]
mod tests_sig_key_path {
    use super::sig_key_path;
    use std::env;
    use std::path::PathBuf;

    fn default_path() -> PathBuf {
        PathBuf::from("/home/hatch/workspace/keys/PL_SIG_KEY")
    }

    #[test]
    fn env_var_set_non_empty_returns_custom_path() {
        env::set_var("PL_SIG_KEY", "/tmp/mykey");
        assert_eq!(sig_key_path(), PathBuf::from("/tmp/mykey"));
        env::remove_var("PL_SIG_KEY");
    }

    #[test]
    fn env_var_empty_returns_default() {
        env::set_var("PL_SIG_KEY", "");
        assert_eq!(sig_key_path(), default_path());
        env::remove_var("PL_SIG_KEY");
    }

    #[test]
    fn env_var_not_set_returns_default() {
        env::remove_var("PL_SIG_KEY");
        assert_eq!(sig_key_path(), default_path());
    }

    #[test]
    fn env_var_invalid_utf8_fallbacks_to_default() {
        // Create an OsStr with non‑UTF‑8 bytes (0xFF 0xFE)
        #[cfg(unix)]
        {
            use std::os::unix::ffi::OsStrExt;
            let bad = OsStr::from_bytes(&[0xff, 0xfe]);
            env::set_var_os("PL_SIG_KEY", bad);
            // var_os succeeds but var() would err; sig_key_path uses var()
            // which returns Err, so we fall back to default.
            assert_eq!(sig_key_path(), default_path());
            env::remove_var("PL_SIG_KEY");
        }
        #[cfg(not(unix))]
        {
            // On non‑Unix we skip this specific adversarial case.
            assert!(true);
        }
    }

    #[test]
    fn env_var_very_long_path_does_not_panic() {
        let long = "/".repeat(10_000);
        env::set_var("PL_SIG_KEY", &long);
        // Should not panic; just return the long path.
        assert_eq!(sig_key_path(), PathBuf::from(long));
        env::remove_var("PL_SIG_KEY");
    }

    #[test]
    fn env_var_contains_hostile_segments_is_returned_as_is() {
        env::set_var("PL_SIG_KEY", "../../../etc/passwd");
        assert_eq!(sig_key_path(), PathBuf::from("../../../etc/passwd"));
        env::remove_var("PL_SIG_KEY");
    }
}
```
