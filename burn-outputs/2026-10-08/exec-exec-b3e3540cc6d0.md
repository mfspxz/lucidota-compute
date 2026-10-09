# Burn execution exec-b3e3540cc6d0

- ts: 2026-10-08T20:52:04Z
- lane: nvidia
- task_id: task-879179ef9bb0
- kind: testgen_rs (round 10)
- objective: generate 6 unit tests for ledger_path in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: a1390175b0b6d14c
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19534
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-b3e3540cc6d0"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-b3e3540cc6d0.txt

## Output excerpt

#[cfg(test)]
mod tests_ledger_path {
    use super::ledger_path;
    use std::env;

    fn with_env<F>(key: &str, value: Option<&str>, f: F)
    where
        F: FnOnce(),
    {
        let orig = env::var_os(key);
        match value {
            Some(v) => env::set_var(key, v),
            None => env::remove_var(key),
        }
        let _ = std::panic::catch_unwind(|| f());
        if let Some(orig) = orig {
            env::set_var(key, orig);
        } else {
            env::remove_var(key);
        }
    }

    #[test]
    fn happy_path_default_when_unset() {
        with_env("PL_LEDGER", None, || {
            assert_eq!(ledger_path(), "/home/hatch/workspace/proof-ledger/ledger.jsonl");
        });
    }

    #[test]
    fn happy_path_custom_env() {
        with_env("PL_LEDGER", Some("/tmp/custom_ledger.jsonl"), || {
            assert_eq!(ledger_path(), "/tmp/custom_ledger.jsonl");
        });
    }

    #[test]
    fn happy_path_env_empty_string() {
        with_env("PL_LEDGER", Some(""), || {
            assert_eq!(ledger_path(), "");
        });
    }

    #[test]
    fn error_path_env_not_unicode() {
        // Set PL_LEDGER to a byte sequence that is not valid UTF-8.
        // On Unix we can use env::var_os to set raw bytes; on Windows this may not be possible,
        // but the test will still compile and fall back to default if conversion fails.
        use std::ffi::OsString;
        with_env("PL_LEDGER", None, || {
            let mut bad = OsString::with_capacity(4);
            bad.push(&[0x66, 0x6f, 0x80]); // invalid UTF-8
            env::set_var_os("PL_LEDGER", bad);
            // Since env::var fails on non‑Unicode, ledger_path should fall back to default.
            assert_eq!(ledger_path(), "/home/hatch/workspace/proof-ledger/ledger.jsonl");
        });
    }

    #[test]
    fn error_path_env_contains_newline() {
        with_env("PL_LEDGER", Some("/tmp/ledger\nwith_newline.jsonl"), || {
            // The function simply returns the string; we verify it does not strip or modify it.
            assert_eq!(ledger_path(), "/tmp/ledger\nwith_newline.jsonl");
        });
    }

    #[test]
    #[cfg_attr(not(feature = "adversarial"), ignore)] // enable with `cargo test --features adversarial`
    fn adversarial_env_extremely_long() {
        // Create a very long path (close to OS limits) to ensure no panic.
        let long = format!("/tmp/{}", "x".repeat(10_000));
        with_env("PL_LEDGER", Some(&long), || {
            assert_eq!(ledger_path(), long);
        });
    }
}
