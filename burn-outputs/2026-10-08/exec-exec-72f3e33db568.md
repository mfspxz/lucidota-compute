# Burn execution exec-72f3e33db568

- ts: 2026-10-08T20:19:56Z
- lane: nvidia
- task_id: task-3395fb55a9c0
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for load in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 81a6dc8cfdf6f4aa
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 17203
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-72f3e33db568"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-72f3e33db568.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_load {
    use super::*;
    use serde_json::{Map, Value};
    use std::fs;
    use std::io::{self, Write};
    use tempfile::TempDir;

    /// Helper to create a temporary ledger file with given JSON content.
    fn with_ledger<F>(content: &str, f: F)
    where
        F: FnOnce(&TempDir),
    {
        let dir = TempDir::new().expect("temp dir");
        let ledger_path = dir.path().join("ledger.json");
        let mut file = fs::File::create(&ledger_path).expect("create ledger");
        file.write_all(content.as_bytes())
            .expect("write ledger");
        // Assuming ledger::read_strict reads from "./ledger.json"
        // Change current directory to the temp dir for the test.
        let _ = std::env::set_current_dir(dir.path());
        f(&dir);
    }

    #[test]
    fn load_happy_path_empty() {
        with_ledger("[]", |_| {
            let res = load();
            assert!(res.is_ok());
            let entries = res.expect("load succeeded");
            assert!(entries.is_empty());
        });
    }

    #[test]
    fn load_happy_path_single_entry() {
        let entry = r#"[{ "kind": "claim", "id": "abc", "subject": "sub", "text": "txt" }]"#;
        with_ledger(entry, |_| {
            let res = load();
            assert!(res.is_ok());
            let entries = res.expect("load succeeded");
            assert_eq!(entries.len(), 1);
            let e = &entries[0];
            assert_eq!(e.get("kind").and_then(|v| v.as_str()), Some("claim"));
            assert_eq!(e.get("id").and_then(|v| v.as_str()), Some("abc"));
        });
    }

    #[test]
    fn load_happy_path_boundary_large() {
        // Create an array with 1000 identical entries.
        let mut vec = Vec::with_capacity(1000);
        for _ in 0..1000 {
            vec.push(
                serde_json::json!({ "kind": "claim", "id": "x", "subject": "", "text": "" }),
            );
        }
        let content = serde_json::to_string(&vec).expect("serialize");
        with_ledger(&content, |_| {
            let res = load();
            assert!(res.is_ok());
            let entries = res.expect("load succeeded");
            assert_eq!(entries.len(), 1000);
        });
    }

    #[test]
    fn load_error_path_missing_file() {
        // Ensure no ledger file exists.
        let _ = fs::remove_file("ledger.json");
        let res = load();
        assert!(res.is_err());
        assert_eq!(res.err(), Some(ExitCode::from(3)));
    }

    #[test]
    fn load_error_path_malformed_json() {
        with_ledger("{ not valid json", |_| {
            let res = load();
            assert!(res.is_err());
            assert_eq!(res.err(), Some(ExitCode::from(3)));
        });
    }

    #[test]
    #[should_panic(expected = "assertion failed")]
    fn load_adversarial_hostile_caller() {
        // Simulate a hostile caller that replaces the ledger with a directory.
        // This causes ledger::read_strict to return an Err, which load maps 
