# Burn execution exec-d79559885cab

- ts: 2026-10-08T20:12:05Z
- lane: nvidia
- task_id: task-9bfa8e91a166
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for read_strict in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 6d512e70d10cc36c
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 17131
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-d79559885cab"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-d79559885cab.txt

## Output excerpt

#[cfg(test)]
mod tests_read_strict {
    use super::*;
    use std::env;
    use std::fs;
    use std::process;

    fn setup_ledger(content: &[u8]) {
        let dir = env::temp_dir().join("pl_test");
        let _ = fs::remove_dir_all(&dir);
        fs::create_dir_all(&dir).unwrap();
        let _ = env::set_current_dir(&dir);
        // Assuming ledger_path() returns "ledger.jsonl" in the current dir
        fs::write("ledger.jsonl", content).unwrap();
    }

    #[test]
    fn read_strict_empty_returns_empty() {
        setup_ledger(b"");
        let result = read_strict().expect("read_strict should succeed");
        let empty: Vec<Map<String, Value>> = Vec::new();
        assert_eq!(result, empty);
    }

    #[test]
    fn read_strict_single_valid_line() {
        let line = r#"{"schema":1,"hash":"abc","data":{}}"#;
        setup_ledger(format!("{}\n", line).as_bytes());
        let result = read_strict().expect("read_strict should succeed");
        assert_eq!(result.len(), 1);
        let obj = &result[0];
        assert_eq!(obj.get("schema").and_then(|v| v.as_i64()), Some(1));
        assert_eq!(obj.get("hash").and_then(|v| v.as_str()), Some("abc"));
    }

    #[test]
    fn read_strict_multiple_lines_ignore_blanks() {
        let lines = vec![
            r#"{"schema":1,"hash":"h1"}"#,
            "",
            "   ",
            r#"{"schema":1,"hash":"h2"}"#,
        ];
        let content = lines.join("\n") + "\n";
        setup_ledger(content.as_bytes());
        let result = read_strict().expect("read_strict should succeed");
        assert_eq!(result.len(), 2);
        assert_eq!(result[0].get("hash").and_then(|v| v.as_str()), Some("h1"));
        assert_eq!(result[1].get("hash").and_then(|v| v.as_str()), Some("h2"));
    }

    #[test]
    fn read_strict_non_utf8_returns_corrupt_line0() {
        setup_ledger(&[0xff, 0xfe]);
        match read_strict() {
            Err(LedgerError::Corrupt { line, msg }) => {
                assert_eq!(line, 0);
                assert!(msg.contains("not UTF-8"));
            }
            other => panic!("expected Corrupt line 0, got {:?}", other),
        }
    }

    #[test]
    fn read_strict_missing_final_newline() {
        let line = r#"{"schema":1,"hash":"x"}"#;
        setup_ledger(line.as_bytes());
        match read_strict() {
            Err(LedgerError::Corrupt { line: ln, msg }) => {
                assert_eq!(ln, 1);
                assert!(msg.contains("final line not newline-terminated"));
            }
            other => panic!("expected Corrupt line 1, got {:?}", other),
        }
    }

    #[test]
    fn read_strict_hostile_mixed_invalid
