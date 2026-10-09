# Burn execution exec-ffc34035bb18

- ts: 2026-10-08T20:44:11Z
- lane: nvidia
- task_id: task-92460837fdbe
- kind: testgen_rs (round 7)
- objective: generate 6 unit tests for read_strict in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 756024806deb00f0
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 33271
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-ffc34035bb18"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-ffc34035bb18.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_read_strict {
    use super::*;
    use serde_json::{Map, Value};
    use std::fs::{self, File};
    use std::io::Write;
    use std::path::{Path, PathBuf};

    /// Returns a temporary directory path that is unique to this test.
    fn temp_dir() -> PathBuf {
        let mut p = std::env::temp_dir();
        p.push(format!("lucidota_test_{}", std::process::id()));
        let _ = fs::create_dir_all(&p);
        p
    }

    /// Creates a file named `kind` inside a temporary directory, writes `content`,
    /// and returns the full path to the file.
    fn make_test_file(kind: &str, content: &str) -> PathBuf {
        let dir = temp_dir();
        let file_path = dir.join(kind);
        let mut f = File::create(&file_path).expect("create test file");
        f.write_all(content.as_bytes())
            .expect("write to test file");
        file_path
    }

    #[test]
    fn read_strict_empty_file_returns_empty_vec() {
        let kind = "empty_kind";
        let path = make_test_file(kind, "");
        // Ensure file_for(kind) points to our temp file by overriding env or using a wrapper.
        // Since we cannot change file_for, we rely on the test environment having the file
        // in the expected location. For this unit test we set the environment variable
        // that file_for reads (if any) – but as we don't know its implementation we simply
        // place the file where the crate expects it: the current working directory.
        // To keep the test self‑contained we copy the file to the cwd.
        let cwd_file = std::env::current_dir().unwrap().join(kind);
        fs::copy(&path, &cwd_file).expect("copy test file to cwd");
        let result = read_strict(kind);
        assert!(result.is_ok());
        assert_eq!(result.unwrap(), Vec::<Map<String, Value>>::new());
        let _ = fs::remove_file(&cwd_file);
    }

    #[test]
    fn read_strict_valid_schema2_lines() {
        let kind = "constitution";
        // Minimal constitution record with schema 2
        let rec = r#"{"schema":2,"id":"x1","statement":"s","scope":"g","authority":"a","enforcement_point":"ep","violation_behavior":"vb","evidence_method":"em","severity":"low","status":"active"}"#;
        let content = format!("{}\n{}\n", rec, rec);
        let path = make_test_file(kind, &content);
        let cwd_file = std::env::current_dir().unwrap().join(kind);
        fs::copy(&path, &cwd_file).expect("copy test file");
        let result = read_strict(kind);
        assert!(result.is_ok());
        let vec = result.unwrap();
        assert_eq!(vec.len(), 2);
        // Spot‑check first record
        assert_eq!(vec[0]["schema"], Value::Number(2.into()));
        assert_eq!(vec[0]["id"], Value::String("x1".into()));
        let _ = fs::remove_file(&cwd_file);
    }

    #[test]
    fn read_strict_boundary_schema_values() {
        let kind = "contracts";
        // Use the constants from the crate; we assume SCHEMA_MIN_READ = 1 and SCHEM
