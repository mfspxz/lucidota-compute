# Burn execution exec-727577183bbb

- ts: 2026-10-08T20:13:41Z
- lane: nvidia
- task_id: task-67b0b24d9258
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for read_strict in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: d68c22e4157ec0f5
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19390
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-727577183bbb"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-727577183bbb.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_read_strict {
    use super::{read_strict, StoreError};
    use std::env;
    use std::fs;
    use std::path::{Path, PathBuf};

    /// Returns a temporary directory and sets it as the current working directory.
    /// The original directory is restored when the returned guard is dropped.
    struct TempDirGuard {
        original: PathBuf,
    }

    impl TempDirGuard {
        fn new() -> Self {
            let original = env::current_dir().expect("failed to get current dir");
            let temp_dir = env::temp_dir().join(format!(
                "lucidota_test_{}",
                std::time::SystemNow::now()
                    .duration_since(std::time::UNIX_EPOCH)
                    .unwrap()
                    .as_nanos()
            ));
            fs::create_dir_all(&temp_dir).expect("failed to create temp dir");
            env::set_current_dir(&temp_dir).expect("failed to change dir");
            Self { original }
        }
    }

    impl Drop for TempDirGuard {
        fn drop(&mut self) {
            let _ = env::set_current_dir(&self.original);
            // Optionally clean up the temp dir; leaving it is fine for tests.
        }
    }

    fn write_file<P: AsRef<Path>>(path: P, contents: &str) {
        fs::write(path, contents).expect("failed to write test file");
    }

    #[test]
    fn reads_empty_file_returns_empty_vec() {
        let _guard = TempDirGuard::new();
        write_file("constitution.jsonl", "");
        let result = read_strict("constitution").expect("read_strict failed");
        assert_eq!(result, Vec::<serde_json::Map<String, serde_json::Value>>::new());
    }

    #[test]
    fn reads_single_valid_schema2_line() {
        let _guard = TempDirGuard::new();
        let line = r#"{"id":"x1","statement":"S","scope":"g","authority":"a","enforcement_point":"p","violation_behavior":"v","evidence_method":"e","severity":"high","status":"active","schema":2}"#;
        write_file("constitution.jsonl", line);
        let result = read_strict("constitution").expect("read_strict failed");
        assert_eq!(result.len(), 1);
        let obj = &result[0];
        assert_eq!(obj.get("id").and_then(|v| v.as_str()), Some("x1"));
        assert_eq!(obj.get("schema").and_then(|v| v.as_i64()), Some(2));
    }

    #[test]
    fn reads_multiple_lines_with_mixed_whitespace() {
        let _guard = TempDirGuard::new();
        let lines = vec![
            r#"{"id":"i1","statement":"S1","scope":"sc1","authority":"au1","enforcement_point":"ep1","violation_behavior":"vb1","evidence_method":"em1","severity":"low","status":"inactive","schema":2}"#,
            "", // empty line
            "   \t   ", // whitespace only
            r#"{"id":"i2","statement":"S2","scope":"sc2","authority":"au2","enforcement_point":"ep2","violation_behavior":"vb2","evidence_method":"em2","severity":"medium","status":"active","schema":2}"#,
        ];
        write_file("constitution.jsonl", lines.join("\n"));
      
