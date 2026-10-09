# Burn execution exec-24d26f5fe875

- ts: 2026-10-08T20:34:21Z
- lane: nvidia
- task_id: task-4eb110ba26bd
- kind: testgen_rs (round 4)
- objective: generate 6 unit tests for read_strict in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 8997de2f7a14dd1f
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 25473
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-24d26f5fe875"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-24d26f5fe875.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_read_strict {
    use super::*;
    use serde_json::{Map, Value};
    use std::env;
    use std::fs;
    use std::io::Write;
    use std::path::PathBuf;

    /// Helper: run `f` with a temporary directory as cwd and a file named
    /// `<kind>.jsonl` containing `content`. Restores original cwd after.
    fn with_temp_dir<F>(kind: &str, content: &str, mut f: F)
    where
        F: FnMut(PathBuf),
    {
        let orig_cwd = env::current_dir().expect("get cwd");
        let temp_dir = env::temp_dir();
        let dir = temp_dir.join(format!("lucidota_test_{}", rand::random::<u64>()));
        fs::create_dir_all(&dir).expect("create temp dir");
        env::set_current_dir(&dir).expect("set cwd");

        let file_path = dir.join(format!("{}.jsonl", kind));
        let mut file = fs::File::create(&file_path).expect("create test file");
        file.write_all(content.as_bytes())
            .expect("write test file");

        f(file_path);

        // Restore original cwd (ignore errors; best effort)
        let _ = env::set_current_dir(&orig_cwd);
        let _ = fs::remove_dir_all(&dir);
    }

    #[test]
    fn happy_path_empty_file_returns_empty_vec() {
        with_temp_dir("constitution", "", |_path| {
            let res = read_strict("constitution");
            assert!(res.is_ok());
            assert_eq!(res.unwrap().len(), 0);
        });
    }

    #[test]
    fn happy_path_single_valid_schema2_line() {
        let json_line = r#"{"schema":2}"#;
        with_temp_dir("contracts", json_line, |_path| {
            let res = read_strict("contracts");
            assert!(res.is_ok());
            let vec = res.unwrap();
            assert_eq!(vec.len(), 1);
            let obj = &vec[0];
            assert_eq!(obj.get("schema").and_then(|v| v.as_i64()), Some(2));
        });
    }

    #[test]
    fn happy_path_multiple_valid_lines() {
        let lines = vec![
            r#"{"schema":2, "id":"a"}"#,
            r#"{"schema":2, "id":"b"}"#,
            r#"{"schema":2, "id":"c"}"#,
        ]
        .join("\n");
        with_temp_dir("decisions", &lines, |_path| {
            let res = read_strict("decisions");
            assert!(res.is_ok());
            let vec = res.unwrap();
            assert_eq!(vec.len(), 3);
            for (i, obj) in vec.iter().enumerate() {
                assert_eq!(
                    obj.get("id").and_then(|v| v.as_str()),
                    Some(format!("{}", b'a' + i as u8).as_str())
                );
            }
        });
    }

    #[test]
    fn error_path_malformed_json_returns_corrupt() {
        let bad_line = r#"not json at all"#;
        with_temp_dir("supersessions", bad_line, |_path| {
            let res = read_strict("supersessions");
            assert!(res.is_err());
            if let StoreError::Corrupt { file, line, msg } = res.unwrap_err() {
                assert_eq!(line, 1);
                assert!(msg.contains("invalid JSON"));
                
