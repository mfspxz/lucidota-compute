# Burn execution exec-f238e8752a4e

- ts: 2026-10-08T21:11:51Z
- lane: nvidia
- task_id: task-4bdf4981fa51
- kind: testgen_rs (round 16)
- objective: generate 6 unit tests for read_strict in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: fdee05a534e3cb41
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 25375
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-f238e8752a4e"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-f238e8752a4e.txt

## Output excerpt

#[cfg(test)]
mod tests_read_strict {
    use super::*;
    use std::env;
    use std::fs;
    use std::io::Write;

    fn with_ledger<F>(contents: &[u8], mut f: F)
    where
        F: FnMut(&std::path::Path),
    {
        let mut dir = env::temp_dir();
        dir.push(format!("ledger_test_{}", std::process::id()));
        let _ = fs::create_dir_all(&dir);
        let ledger_path = dir.join("ledger");
        env::set_var("LEDGER_PATH", ledger_path.to_string_lossy().as_ref());
        let _ = fs::write(&ledger_path, contents);
        f(&ledger_path);
        let _ = env::remove_var("LEDGER_PATH");
        let _ = fs::remove_dir_all(&dir);
    }

    #[test]
    fn read_strict_empty_file_returns_empty_vec() {
        with_ledger(b"", |path| {
            assert_eq!(read_strict().unwrap(), Vec::<Map<String, Value>>::new());
        });
    }

    #[test]
    fn read_strict_single_valid_line() {
        let line = r#"{"schema":1,"hash":"abc","data":{}}"#;
        with_ledger(format!("{}\n", line).as_bytes(), |_| {
            let out = read_strict().expect("read_strict failed");
            assert_eq!(out.len(), 1);
            assert_eq!(out[0]["schema"], Value::Number(1.into()));
            assert_eq!(out[0]["hash"], Value::String("abc".to_string()));
        });
    }

    #[test]
    fn read_strict_multiple_lines_preserves_order() {
        let lines = vec![
            r#"{"schema":1,"hash":"first"}"#,
            r#"{"schema":1,"hash":"second"}"#,
            r#"{"schema":1,"hash":"third"}"#,
        ];
        let data = lines.join("\n") + "\n";
        with_ledger(data.as_bytes(), |_| {
            let out = read_strict().expect("read_strict failed");
            assert_eq!(out.len(), 3);
            for (i, entry) in out.iter().enumerate() {
                assert_eq!(entry["hash"], Value::String(format!("{}", if i == 0 { "first" } else if i == 1 { "second" } else { "third" })));
            }
        });
    }

    #[test]
    fn read_strict_non_utf8_file_errors() {
        // Write raw bytes that are not valid UTF-8
        let bad = vec![0xff, 0xfe];
        with_ledger(&bad, |_| {
            let err = read_strict().expect_err("expected error");
            match err {
                LedgerError::Corrupt { line, msg } => {
                    assert_eq!(line, 0);
                    assert!(msg.contains("not UTF-8"));
                }
                _ => panic!("unexpected error variant: {:?}", err),
            }
        });
    }

    #[test]
    fn read_strict_missing_final_newline_errors() {
        // No newline at end of file
        let data = r#"{"schema":1,"hash":"x"}"#;
        with_ledger(data.as_bytes(), |_| {
            let err = read_strict().expect_err("expected error");
            match err {
                LedgerError::Corrupt { line, msg } => {
                    assert_eq!(line, 1);
                    assert!(msg.contains("final line not newline-terminated"));
                }
                _ => panic!
