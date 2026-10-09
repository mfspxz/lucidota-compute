# Burn execution exec-46c35782bc81

- ts: 2026-10-08T20:58:40Z
- lane: nvidia
- task_id: task-e11680794892
- kind: testgen_rs (round 12)
- objective: generate 6 unit tests for read_strict in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 0c5257568b2b527b
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 23631
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-46c35782bc81"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-46c35782bc81.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_read_strict {
    use crate::ledger::{read_strict, LedgerError};
    use serde_json::{Map, Value};
    use std::env;
    use std::fs;
    use std::path::Path;

    /// Runs `f` in a temporary directory, restoring the original cwd afterwards.
    fn with_temp_dir<F>(f: F)
    where
        F: FnOnce(&Path),
    {
        let temp_dir = env::temp_dir().join(format!(
            "test_read_strict_{}",
            std::process::id()
        ));
        let _ = fs::remove_dir_all(&temp_dir);
        fs::create_dir_all(&temp_dir).expect("create temp dir");
        let current = env::current_dir().expect("get current dir");
        env::set_current_dir(&temp_dir).expect("set cwd to temp dir");
        f(&temp_dir);
        let _ = env::set_current_dir(current);
        let _ = fs::remove_dir_all(&temp_dir);
    }

    #[test]
    fn returns_empty_when_ledger_missing() {
        with_temp_dir(|_| {
            assert_eq!(read_strict().unwrap(), Vec::<Map<String, Value>>::new());
        });
    }

    #[test]
    fn reads_single_valid_entry() {
        with_temp_dir(|dir| {
            let entry = serde_json::json!({
                "schema": 1_i64,
                "hash": "abcd1234",
                "note": "test"
            });
            let line = entry.to_string();
            let path = dir.join("ledger.jsonl");
            fs::write(&path, format!("{}\n", line)).expect("write ledger");
            let out = read_strict().expect("read succeeded");
            assert_eq!(out.len(), 1);
            assert_eq!(out[0]["schema"], Value::Number(1.into()));
            assert_eq!(out[0]["hash"], Value::String("abcd1234".into()));
            assert_eq!(out[0]["note"], Value::String("test".into()));
        });
    }

    #[test]
    fn reads_multiple_entries_in_order() {
        with_temp_dir(|dir| {
            let lines = vec![
                r#"{"schema":1,"hash":"a","idx":0}"#,
                r#"{"schema":1,"hash":"b","idx":1}"#,
                r#"{"schema":1,"hash":"c","idx":2}"#,
            ];
            let path = dir.join("ledger.jsonl");
            fs::write(
                &path,
                lines.iter()
                    .map(|l| format!("{}\n", l))
                    .collect::<String>(),
            )
            .expect("write ledger");
            let out = read_strict().expect("read succeeded");
            assert_eq!(out.len(), 3);
            for (i, entry) in out.iter().enumerate() {
                assert_eq!(entry["idx"], Value::Number(i.into()));
                assert_eq!(
                    entry["hash"],
                    Value::String(char::from_u32(b'a' + i as u32).unwrap().to_string())
                );
            }
        });
    }

    #[test]
    fn err_on_missing_trailing_newline() {
        with_temp_dir(|dir| {
            let path = dir
