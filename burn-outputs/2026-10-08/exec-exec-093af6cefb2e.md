# Burn execution exec-093af6cefb2e

- ts: 2026-10-08T20:19:45Z
- lane: nvidia
- task_id: task-194ad9e1eb1f
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for read_strict in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 4bebc0be690cbbb2
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 17556
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-093af6cefb2e"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-093af6cefb2e.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_read_strict {
    use super::*;
    use std::collections::HashMap;
    use std::env;
    use std::fs;
    use std::io::Write;
    use tempfile::TempDir;

    fn with_temp_dir<F>(mut f: F)
    where
        F: FnMut(&TempDir),
    {
        let dir = TempDir::new().expect("create temp dir");
        let _ = env::set_current_dir(dir.path());
        f(&dir);
        let _ = env::set_current_dir(env::temp_dir()); // revert to avoid side‑effects
    }

    #[test]
    fn happy_path_empty_ledger() {
        with_temp_dir(|_| {
            assert_eq!(read_strict().expect("should succeed"), Vec::<HashMap<String, serde_json::Value>>::new());
        });
    }

    #[test]
    fn happy_path_single_valid_entry() {
        with_temp_dir(|dir| {
            let entry = r#"{"schema":1,"hash":"abc","data":{}}"#;
            fs::File::create(dir.path().join("ledger.jsonl"))
                .expect("create file")
                .write_all(entry.as_bytes())
                .expect("write entry")
                .write_all(b"\n")
                .expect("write newline");
            let mut expected = HashMap::new();
            expected.insert("schema".to_string(), serde_json::json!(1));
            expected.insert("hash".to_string(), serde_json::json!("abc"));
            expected.insert("data".to_string(), serde_json::json!({}));
            assert_eq!(read_strict().expect("should succeed"), vec![expected]);
        });
    }

    #[test]
    fn happy_path_multiple_entries_and_blank_lines() {
        with_temp_dir(|dir| {
            let lines = vec![
                r#"{"schema":1,"hash":"first"}"#,
                "", // blank line
                r#"{"schema":1,"hash":"second"}"#,
                "   ", // whitespace only
                r#"{"schema":1,"hash":"third"}"#,
            ];
            let mut f = fs::File::create(dir.path().join("ledger.jsonl")).expect("create file");
            for line in lines {
                writeln!(f, "{}", line).expect("write line");
            }
            let mut exp1 = HashMap::new();
            exp1.insert("schema".to_string(), serde_json::json!(1));
            exp1.insert("hash".to_string(), serde_json::json!("first"));
            let mut exp2 = HashMap::new();
            exp2.insert("schema".to_string(), serde_json::json!(1));
            exp2.insert("hash".to_string(), serde_json::json!("second"));
            let mut exp3 = HashMap::new();
            exp3.insert("schema".to_string(), serde_json::json!(1));
            exp3.insert("hash".to_string(), serde_json::json!("third"));
            assert_eq!(
                read_strict().expect("should succeed"),
                vec![exp1, exp2, exp3]
            );
        });
    }

    #[test]
    fn error_path_file_not_utf8() {
        with_temp_dir(|dir| {
            let mut f = fs::File::create(dir.path().join("ledger.jsonl")).expect("create file");
            f.write_all(&[0xfe, 0xff, 0x80]).expect("write invalid utf8");
