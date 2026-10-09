# Burn execution exec-0688abaefe2b

- ts: 2026-10-08T21:20:01Z
- lane: nvidia
- task_id: task-aa342e644822
- kind: testgen_rs (round 18)
- objective: generate 6 unit tests for read_strict in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: b86963f1a9e7effa
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=no, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 24512
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-0688abaefe2b"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-0688abaefe2b.txt

## Output excerpt

#[cfg(test)]
mod tests_read_strict {
    use super::*;
    use std::env;
    use std::fs;
    use std::path::{Path, PathBuf};

    /// Helper: create a temporary file for `kind` with given `content`.
    /// Assumes `file_for` builds a path like `<base>/<kind>.jsonl`.
    fn setup_file(kind: &str, content: &str) -> PathBuf {
        let tmpdir = env::temp_dir().join(format!("canon_test_{}", env::var("PID").unwrap_or_else(|_| "0".to_string())));
        fs::create_dir_all(&tmpdir).ok();
        // Use a known env var if the crate respects it; otherwise rely on relative path.
        env::set_var("CANON_STORE_DIR", &tmpdir);
        let path = tmpdir.join(format!("{}.jsonl", kind));
        fs::write(&path, content).expect("write test file");
        path
    }

    #[test]
    fn test_read_strict_empty_file_returns_empty() {
        let _p = setup_file("constitution", "");
        let res = read_strict("constitution");
        assert!(res.is_ok());
        assert_eq!(res.unwrap().len(), 0);
    }

    #[test]
    fn test_read_strict_single_valid_line() {
        let json = r#"{"schema":2,"id":"x","statement":"y","scope":"z","authority":"a","enforcement_point":"b","violation_behavior":"c","evidence_method":"d","severity":"e","status":"f"}"#;
        let _p = setup_file("contracts", json);
        let res = read_strict("contracts");
        assert!(res.is_ok());
        let vec = res.unwrap();
        assert_eq!(vec.len(), 1);
        assert_eq!(vec[0]["id"].as_str().unwrap(), "x");
    }

    #[test]
    fn test_read_strict_multiple_lines_boundary_schema() {
        let min = SCHEMA_MIN_READ;
        let max = SCHEMA;
        let line_min = format!(r#"{{"schema":{}}}"#, min);
        let line_max = format!(r#"{{"schema":{}}}"#, max);
        let content = format!("{}\n{}\n", line_min, line_max);
        let _p = setup_file("decisions", content);
        let res = read_strict("decisions");
        assert!(res.is_ok());
        let vec = res.unwrap();
        assert_eq!(vec.len(), 2);
        assert_eq!(vec[0]["schema"].as_i64().unwrap(), min);
        assert_eq!(vec[1]["schema"].as_i64().unwrap(), max);
    }

    #[test]
    fn test_read_strict_file_not_found_returns_empty() {
        // Ensure no file exists for this kind.
        env::remove_var("CANON_STORE_DIR");
        let res = read_strict("nonexistent_kind");
        assert!(res.is_ok());
        assert_eq!(res.unwrap().len(), 0);
    }

    #[test]
    fn test_read_strict_io_error_on_directory() {
        // Point to a directory instead of a file.
        let tmpdir = env::temp_dir().join("canon_io_test");
        fs::create_dir_all(&tmpdir).ok();
        env::set_var("CANON_STORE_DIR", &tmpdir);
        // Create a subdirectory with the kind name; read_strict will try to read it as a file.
        let kind_dir = tmpdir.join("supersessions");
        fs::create_dir_all(&kind_dir).ok();
        let res = read_strict("supersessions");
        assert!(res.is_err());
        if let StoreError:
