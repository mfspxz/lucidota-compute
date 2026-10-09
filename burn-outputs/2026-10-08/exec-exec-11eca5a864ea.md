# Burn execution exec-11eca5a864ea

- ts: 2026-10-08T20:57:07Z
- lane: nvidia
- task_id: task-c648d8535af4
- kind: testgen_rs (round 11)
- objective: generate 6 unit tests for read_strict in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 77ac0ae629561d5d
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 28585
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-11eca5a864ea"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-11eca5a864ea.txt

## Output excerpt

#[cfg(test)]
mod tests_read_strict {
    use super::*;
    use std::fs::File;
    use std::io::Write;
    use std::env;
    use std::process;
    use serde_json::{Value, Map};

    fn with_file<F>(kind: &str, content: &str, mut f: F)
    where
        F: FnMut(Result<Vec<Map<String, Value>>, StoreError>),
    {
        let mut dir = env::temp_dir();
        let file_name = format!("{}_{}", kind, process::id());
        dir.push(&file_name);
        let _ = File::create(&dir).and_then(|mut f| f.write_all(content.as_bytes()));
        let result = read_strict(kind);
        let _ = std::fs::remove_file(&dir);
        f(result);
    }

    #[test]
    fn test_read_strict_empty_file_returns_empty() {
        with_file("constitution", "", |res| {
            assert_eq!(res, Ok(vec![]));
        });
    }

    #[test]
    fn test_read_strict_single_valid_line() {
        let line = r#"{"schema":2,"id":"x","statement":"y","scope":"z","authority":"a","enforcement_point":"b","violation_behavior":"c","evidence_method":"d","severity":"e","status":"f"}"#;
        with_file("constitution", line, |res| {
            assert!(res.is_ok());
            let maps = res.unwrap();
            assert_eq!(maps.len(), 1);
            let m = &maps[0];
            assert_eq!(m.get("id").and_then(Value::as_str), Some("x"));
            assert_eq!(m.get("schema").and_then(Value::as_i64), Some(2));
        });
    }

    #[test]
    fn test_read_strict_multiple_valid_lines() {
        let lines = vec![
            r#"{"schema":2,"id":"a","statement":"b","scope":"c","authority":"d","enforcement_point":"e","violation_behavior":"f","evidence_method":"g","severity":"h","status":"i"}"#,
            r#"{"schema":2,"id":"j","statement":"k","scope":"l","authority":"m","enforcement_point":"n","violation_behavior":"o","evidence_method":"p","severity":"q","status":"r"}"#,
        ];
        with_file("constitution", &lines.join("\n"), |res| {
            assert!(res.is_ok());
            let maps = res.unwrap();
            assert_eq!(maps.len(), 2);
            assert_eq!(maps[0].get("id").and_then(Value::as_str), Some("a"));
            assert_eq!(maps[1].get("id").and_then(Value::as_str), Some("j"));
        });
    }

    #[test]
    fn test_read_strict_missing_file_returns_empty() {
        // Use a kind that is unlikely to have a file created by the test harness.
        with_file("__nonexistent_kind_12345", "", |res| {
            assert_eq!(res, Ok(vec![]));
        });
    }

    #[test]
    fn test_read_strict_corrupt_json_line() {
        let line = r#"not json at all"#;
        with_file("constitution", line, |res| {
            assert!(res.is_err());
            if let Err(StoreError::Corrupt { ref file, line: ln, .. }) = res {
                assert_eq!(file, "constitution");
                assert_eq!(ln, 1);
            } else {
                panic!("expected StoreError::Corrupt");
            }
        });
    }

    #[test]
    fn test_read_strict_adversarial_schem
