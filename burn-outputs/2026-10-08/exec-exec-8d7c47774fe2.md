# Burn execution exec-8d7c47774fe2

- ts: 2026-10-08T20:55:32Z
- lane: nvidia
- task_id: task-ed879f7d9483
- kind: testgen_rs (round 11)
- objective: generate 6 unit tests for load in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: abbce9805dd66ff6
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 20009
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-8d7c47774fe2"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-8d7c47774fe2.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_load {
    use super::*;
    use serde_json::{Map, Value, json};
    use std::env;
    use std::fs;
    use std::path::PathBuf;

    /// Helper to temporarily set the working directory to a temp dir and run a closure.
    fn with_temp_dir<F>(mut f: F)
    where
        F: FnMut(PathBuf),
    {
        let original = env::current_dir().expect("failed to get cwd");
        let temp = env::temp_dir();
        let dir = temp.join(format!("test-ledger-{}", rand::random::<u64>()));
        fs::create_dir_all(&dir).expect("failed to create temp dir");
        env::set_current_dir(&dir).expect("failed to change cwd");
        f(dir.clone());
        // restore original cwd
        env::set_current_dir(original).expect("failed to restore cwd");
        // clean up
        let _ = fs::remove_dir_all(dir);
    }

    #[test]
    fn load_happy_path_valid_ledger() {
        with_temp_dir(|dir| {
            let ledger_path = dir.join("ledger.json");
            let data = r#"[
                {"kind":"claim","id":"c1","subject":"s","text":"t"},
                {"kind":"note","id":"n1","subject":"","text":""}
            ]"#;
            fs::write(&ledger_path, data).expect("write ledger");
            let result = load();
            assert!(result.is_ok());
            let entries = result.expect("load ok");
            assert_eq!(entries.len(), 2);
            assert_eq!(entries[0]["kind"], json!("claim"));
            assert_eq!(entries[0]["id"], json!("c1"));
            assert_eq!(entries[1]["kind"], json!("note"));
        });
    }

    #[test]
    fn load_boundary_empty_ledger() {
        with_temp_dir(|dir| {
            let ledger_path = dir.join("ledger.json");
            fs::write(&ledger_path, "[]").expect("write empty ledger");
            let result = load();
            assert!(result.is_ok());
            let entries = result.expect("load ok");
            assert!(entries.is_empty());
        });
    }

    #[test]
    fn load_boundary_single_minimal_entry() {
        with_temp_dir(|dir| {
            let ledger_path = dir.join("ledger.json");
            let data = r#"[{"kind":"claim","id":"x","subject":"","text":""}]"#;
            fs::write(&ledger_path, data).expect("write ledger");
            let result = load();
            assert!(result.is_ok());
            let entries = result.expect("load ok");
            assert_eq!(entries.len(), 1);
            assert_eq!(entries[0]["kind"], json!("claim"));
            assert_eq!(entries[0]["id"], json!("x"));
        });
    }

    #[test]
    fn load_error_path_missing_ledger() {
        with_temp_dir(|_dir| {
            // Ensure no ledger file exists
            let result = load();
            assert!(result.is_err());
            assert_eq!(result.err(), Some(ExitCode::from(3)));
        });
    }

    #[test]
    fn load_error_path_malformed_json() {
        with_temp_dir(|dir| {
            let ledger_path = dir.join("ledger.json");
            fs::writ
