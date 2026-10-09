# Burn execution exec-36982cb171f2

- ts: 2026-10-08T20:35:47Z
- lane: nvidia
- task_id: task-eaf9d1b3177f
- kind: testgen_rs (round 5)
- objective: generate 6 unit tests for read_strict in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 1222b6e4d96b0e68
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 12763
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-36982cb171f2"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-36982cb171f2.txt

## Output excerpt

#[cfg(test)]
mod tests_read_strict {
    use super::*;
    use std::fs;
    use std::env;
    use std::path::PathBuf;

    fn setup_temp_dir() -> PathBuf {
        let temp = env::temp_dir();
        let dir = temp.join(format!("ledger_test_{}", rand::random::<u64>()));
        fs::create_dir_all(&dir).unwrap();
        env::set_current_dir(&dir).unwrap();
        dir
    }

    #[test]
    fn read_strict_empty_ledger_returns_empty_vec() {
        let _dir = setup_temp_dir();
        let result = read_strict().expect("read_strict should succeed");
        assert!(result.is_empty());
    }

    #[test]
    fn read_strict_single_valid_entry() {
        let _dir = setup_temp_dir();
        let entry = r#"{"schema":1,"hash":"abc","data":{}}"#;
        fs::write(ledger_path(), format!("{}\n", entry)).unwrap();
        let result = read_strict().expect("read_strict should succeed");
        assert_eq!(result.len(), 1);
        assert_eq!(result[0]["schema"], 1.into());
        assert_eq!(result[0]["hash"], "abc".into());
    }

    #[test]
    fn read_strict_multiple_entries_skips_blank_lines() {
        let _dir = setup_temp_dir();
        let lines = vec![
            r#"{"schema":1,"hash":"a","data":{}}"#,
            "",
            "   ",
            r#"{"schema":1,"hash":"b","data":{"x":1}}"#,
            "\n",
            r#"{"schema":1,"hash":"c","data":{}}"#,
        ];
        fs::write(ledger_path(), lines.join("\n")).unwrap();
        let result = read_strict().expect("read_strict should succeed");
        assert_eq!(result.len(), 3);
        assert_eq!(result[0]["hash"], "a".into());
        assert_eq!(result[1]["hash"], "b".into());
        assert_eq!(result[2]["hash"], "c".into());
    }

    #[test]
    fn read_strict_unterminated_tail_returns_corrupt_error() {
        let _dir = setup_temp_dir();
        // two complete lines + a third line without newline
        let content = r#"{"schema":1,"hash":"first","data":{}}
{"schema":1,"hash":"second","data":{}}
{"schema":1,"hash":"third","data":{}"#;
        fs::write(ledger_path(), content).unwrap();
        match read_strict() {
            Err(LedgerError::Corrupt { line, msg }) => {
                assert_eq!(line, 3);
                assert!(msg.contains("final line not newline-terminated"));
            }
            other => panic!("expected Corrupt error, got {:?}", other),
        }
    }

    #[test]
    fn read_strict_invalid_json_line_returns_corrupt_error() {
        let _dir = setup_temp_dir();
        let bad = r#"not json at all"#;
        fs::write(ledger_path(), format!("{}\n", bad)).unwrap();
        match read_strict() {
            Err(LedgerError::Corrupt { line, msg }) => {
                assert_eq!(line, 1);
                assert!(msg.contains("invalid JSON"));
            }
            other => panic!("expected Corrupt error, got {:?}", other),
        }
    }

    #[test]
    fn read_strict_non_object_top_level_returns_corrupt_error() {
        let _dir = setup_t
