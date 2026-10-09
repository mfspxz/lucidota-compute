# Burn execution exec-4538ad4368e7

- ts: 2026-10-08T20:34:13Z
- lane: nvidia
- task_id: task-25bbf5b887c7
- kind: testgen_rs (round 4)
- objective: generate 6 unit tests for canon_dir in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 537d1268dc25623a
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21491
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-4538ad4368e7"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-4538ad4368e7.txt

## Output excerpt

Internal reasoning: The task is to write six unit tests for the `canon_dir` function. I need to keep my analysis under 300 tokens, then output only the test module code. I'll plan the tests: three happy/boundary (default, custom env var, empty string env var), two error-path (non‑Unicode env var fallback, env var with invalid Unicode leading to default), and one adversarial (extremely long path, tricky components). I'll use `super::canon_dir`, manipulate environment with `std::env::set_var` and `remove_var`, and assert equality of `PathBuf`. All tests will be in a `#[cfg(test)] mod tests_canon_dir`. No extra prose.

Now produce the final answer: only the test module code.

```rust
#[cfg(test)]
mod tests_canon_dir {
    use super::canon_dir;
    use std::env;
    use std::path::PathBuf;

    fn with_var<F>(name: &str, value: Option<&str>, test: F)
    where
        F: FnOnce(),
    {
        let prev = env::var_os(name);
        if let Some(v) = value {
            env::set_var(name, v);
        } else {
            env::remove_var(name);
        }
        test();
        if let Some(v) = prev {
            env::set_var(name, v);
        } else {
            env::remove_var(name);
        }
    }

    #[test]
    fn test_default_when_unset() {
        with_var("CANON_DIR", None::<&str>, || {
            let expected = PathBuf::from("/home/hatch/workspace/canon");
            assert_eq!(canon_dir(), expected);
        });
    }

    #[test]
    fn test_custom_path() {
        with_var("CANON_DIR", Some("/tmp/mycanon"), || {
            let expected = PathBuf::from("/tmp/mycanon");
            assert_eq!(canon_dir(), expected);
        });
    }

    #[test]
    fn test_boundary_empty_string() {
        with_var("CANON_DIR", Some(""), || {
            // PathBuf::from("") yields an empty PathBuf
            let expected = PathBuf::from("");
            assert_eq!(canon_dir(), expected);
        });
    }

    #[test]
    fn test_error_path_non_unicode_fallback() {
        // Simulate a non‑Unicode environment variable by using set_var with
        // an OsString that is not valid UTF‑8. This is platform‑specific,
        // but on Unix we can use std::os::unix::ffi::OsStrExt.
        with_var("CANON_DIR", None::<&str>, || {
            use std::ffi::OsString;
            use std::os::unix::ffi::OsStrExt;
            let bad = OsString::from_vec(vec![0xff, 0xfe]); // invalid UTF‑8
            env::set_var("CANON_DIR", &bad);
            // The function should fall back to the default because var() fails.
            let expected = PathBuf::from("/home/hatch/workspace/canon");
            assert_eq!(canon_dir(), expected);
        });
    }

    #[test]
    fn test_error_path_unicode_but_invalid_path() {
        // Even if the string is Unicode, the function does not validate
        // filesystem existence; it just returns the PathBuf.
        with_var("CANON_DIR", Some("/this/path/definitely/does/not/exist"), || {
            let expected = PathBuf:
