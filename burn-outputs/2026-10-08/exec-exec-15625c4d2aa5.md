# Burn execution exec-15625c4d2aa5

- ts: 2026-10-08T21:08:39Z
- lane: nvidia
- task_id: task-edffcaf32ece
- kind: testgen_rs (round 15)
- objective: generate 6 unit tests for read_strict in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: d830a8c06e16a291
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 29069
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-15625c4d2aa5"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-15625c4d2aa5.txt

## Output excerpt

#[cfg(test)]
mod tests_read_strict {
    use super::{read_strict, LedgerError};
    use serde_json::{Map, Value};
    use std::fs;
    use std::io::Write;

    fn ledger_path() -> super::ledger_path {
        super::ledger_path()
    }

    fn setup_ledger(content: &str) {
        let path = ledger_path();
        if let Some(parent) = path.parent() {
            let _ = fs::create_dir_all(parent);
        }
        let mut f = fs::OpenOptions::new()
            .create(true)
            .truncate(true)
            .write(true)
            .open(&path)
            .expect("create ledger file");
        f.write_all(content.as_bytes())
            .expect("write ledger");
        f.sync_all().expect("sync");
    }

    #[test]
    fn test_read_strict_missing_file_returns_empty() {
        let _ = fs::remove_file(ledger_path());
        assert_eq!(read_strict().unwrap(), Vec::<Map<String, Value>>::new());
    }

    #[test]
    fn test_read_strict_empty_file_returns_empty() {
        setup_ledger("");
        assert_eq!(read_strict().unwrap(), Vec::<Map<String, Value>>::new());
        let _ = fs::remove_file(ledger_path());
    }

    #[test]
    fn test_read_strict_single_valid_entry() {
        let json = r#"{ "schema": 1, "hash": "abc", "data": 42 }"#;
        setup_ledger(json);
        let out = read_strict().expect("read succeeded");
        assert_eq!(out.len(), 1);
        assert_eq!(out[0]["schema"], Value::Number(1.into()));
        assert_eq!(out[0]["hash"], Value::String("abc".to_string()));
        assert_eq!(out[0]["data"], Value::Number(42.into()));
        let _ = fs::remove_file(ledger_path());
    }

    #[test]
    fn test_read_strict_multiple_entries_with_trailing_newline() {
        let lines = vec![
            r#"{ "schema": 1, "hash": "h1" }"#,
            r#"{ "schema": 1, "hash": "h2" }"#,
            r#"{ "schema": 1, "hash": "h3" }"#,
        ];
        let content = lines.join("\n") + "\n";
        setup_ledger(&content);
        let out = read_strict().expect("read succeeded");
        assert_eq!(out.len(), 3);
        for (i, entry) in out.iter().enumerate() {
            assert_eq!(entry["schema"], Value::Number(1.into()));
            assert_eq!(
                entry["hash"],
                Value::String(format!("h{}", i + 1))
            );
        }
        let _ = fs::remove_file(ledger_path());
    }

    #[test]
    fn test_read_strict_error_missing_final_newline() {
        let content = r#"{ "schema": 1, "hash": "h1" }"#;
        // No newline at end
        setup_ledger(content);
        match read_strict() {
            Err(LedgerError::Corrupt { line, msg }) => {
                assert_eq!(line, 2); // line after the only line
                assert!(msg.contains("final line not newline-terminated"));
            }
            other => panic!("expected Corrupt error, got {:?}", other),
        }
        let _ = fs::remove_file(ledger_path());
    }

    #[test]
    fn test_read_strict_error_invalid_json(
