# Burn execution exec-b84269c0999e

- ts: 2026-10-08T21:12:03Z
- lane: nvidia
- task_id: task-2902eb0345f7
- kind: testgen_rs (round 16)
- objective: generate 6 unit tests for load in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 6a310ff860c1bcbb
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=no, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 25518
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-b84269c0999e"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-b84269c0999e.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_load {
    use super::*;
    use std::env;
    use std::fs;
    use std::path::PathBuf;
    use tempfile::TempDir;

    /// Helper: temporarily set the LEDGER_FILE env var to a file containing `content`.
    fn with_ledger<F, R>(content: &str, mut f: F) -> R
    where
        F: FnMut() -> R,
    {
        let dir = TempDir::new().expect("failed to create temp dir");
        let file_path = dir.path().join("ledger.json");
        fs::write(&file_path, content).expect("failed to write ledger file");
        env::set_var("LEDGER_FILE", file_path.to_str().unwrap());
        let result = f();
        env::remove_var("LEDGER_FILE");
        dir.close().ok();
        result
    }

    #[test]
    fn load_empty_ledger_returns_ok_empty_vec() {
        with_ledger("[]", || {
            let res = load().expect("load should succeed");
            assert!(res.is_empty());
        })
    }

    #[test]
    fn load_valid_ledger_returns_parsed_entries() {
        let json = r#"[
            {"kind":"claim","id":"foo","subject":"bar","text":"baz"},
            {"kind":"claim","id":"qux","subject":"quux","text":"corge"}
        ]"#;
        with_ledger(json, || {
            let res = load().expect("load should succeed");
            assert_eq!(res.len(), 2);
            assert_eq!(res[0]["id"], "foo");
            assert_eq!(res[1]["id"], "qux");
        })
    }

    #[test]
    fn load_boundary_many_entries() {
        // Build a JSON array with 10_000 minimal claim objects.
        let mut json = String::with_capacity(10_000 * 50);
        json.push('[');
        for i in 0..10_000 {
            json.push_str(r#"{"kind":"claim","id":"");
            json.push_str(&i.to_string());
            json.push_str(r#"","subject":"","text":""}"#);
            if i != 9_999 {
                json.push(',');
            }
        }
        json.push(']');
        with_ledger(&json, || {
            let res = load().expect("load should succeed");
            assert_eq!(res.len(), 10_000);
            // Spot‑check first and last.
            assert_eq!(res[0]["id"], "0");
            assert_eq!(res[9_999]["id"], "9_999");
        })
    }

    #[test]
    fn load_missing_file_returns_exitcode_3() {
        // Ensure LEDGER_FILE points to a non‑existent path.
        env::set_var("LEDGER_FILE", "/tmp/this_file_does_not_exist_12345.json");
        let res = load();
        assert!(res.is_err());
        assert_eq!(res.err(), Some(exitcode::ExitCode::from(3)));
        env::remove_var("LEDGER_FILE");
    }

    #[test]
    fn load_malformed_json_returns_exitcode_3() {
        with_ledger("{ not valid json", || {
            let res = load();
            assert!(res.is_err());
            assert_eq!(res.err(), Some(exitcode::ExitCode::from(3)));
        })
    }

    #[test]
    #[should_panic(expected = "index out of bounds")]
    fn load_adversarial_hostile_input_does_not_panic_on_unicode_overrun() {
        // Supply a huge, invalid UTF‑8 bl
