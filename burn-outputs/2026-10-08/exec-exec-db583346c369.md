# Burn execution exec-db583346c369

- ts: 2026-10-08T20:50:16Z
- lane: nvidia
- task_id: task-53c42674584b
- kind: testgen_rs (round 9)
- objective: generate 6 unit tests for find_id in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: b9b537f347636205
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 24281
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-db583346c369"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-db583346c369.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_find_id {
    use super::*;
    use std::collections::BTreeMap;
    use std::env;
    use std::fs;
    use std::path::{Path, PathBuf};
    use tempfile::TempDir;
    use serde_json::{Map, Value};

    /// Returns a temporary directory and sets the environment variable that the
    /// store uses to locate its data files.  The caller must ensure the variable
    /// is reset after the test (done automatically when the TempDir is dropped).
    fn with_test_store<F>(mut f: F)
    where
        F: FnMut(PathBuf),
    {
        let dir = TempDir::new().expect("failed to create temp dir");
        let store_path = dir.path().to_path_buf();
        env::set_var("CANON_STORE_DIR", &store_path);
        f(store_path);
        // Var will be overwritten by subsequent tests; dropping `dir` cleans up files.
    }

    /// Writes a JSON file for the given `kind` containing `entries`.
    fn write_kind_file(store_dir: &Path, kind: &str, entries: Vec<Map<String, Value>>) {
        let mut path = store_dir.to_path_buf();
        path.push(format!("{}.json", kind));
        let json = serde_json::to_string_pretty(&entries).expect("serialization failed");
        fs::write(&path, json).expect("failed to write store file");
    }

    #[test]
    fn find_id_returns_none_when_store_empty() {
        with_test_store(|_store_dir| {
            let res = find_id("nonexistent-id");
            assert!(res.is_ok());
            assert_eq!(res.unwrap(), None);
        });
    }

    #[test]
    fn find_id_happy_path_simple_entry() {
        with_test_store(|store_dir| {
            let kind = "principles";
            let mut entry: Map<String, Value> = Map::new();
            entry.insert("id".to_string(), Value::String("test-id-1".to_string()));
            entry.insert("statement".to_string(), Value::String("do something".to_string()));
            write_kind_file(&store_dir, kind, vec![entry]);

            let res = find_id("test-id-1");
            assert!(res.is_ok());
            let opt = res.unwrap().expect("expected Some");
            assert_eq!(opt.0, kind);
            // The returned map should contain at least the id and statement fields.
            assert_eq!(
                opt.1.get("id
