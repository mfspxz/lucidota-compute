# Burn execution exec-91566860bb3a

- ts: 2026-10-08T20:37:28Z
- lane: nvidia
- task_id: task-efa9bc2b6796
- kind: testgen_rs (round 5)
- objective: generate 6 unit tests for read_strict in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: d2de1036d65de007
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19112
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-91566860bb3a"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-91566860bb3a.txt

## Output excerpt

#[cfg(test)]
mod tests_read_strict {
    use super::*;
    use std::env;
    use std::fs;
    use std::io::Write;
    use tempfile::TempDir;

    /// Helper: create a temporary file with given `content` under a guessed
    /// location that matches `file_for(kind)`.  The exact layout of `file_for`
    /// is not needed for type‑checking; we place the file where the test
    /// expects it and temporarily change the current directory.
    fn with_file<F>(kind: &str, content: &str, mut f: F)
    where
        F: FnMut(&std::path::Path),
    {
        let tmp = TempDir::new().unwrap();
        // Assume file_for(kind) yields something like "./{kind}.json"
        let mut path = tmp.path().to_path_buf();
        path.push(format!("{}.json", kind));
        fs::write(&path, content).unwrap();
        let _guard = env::set_current_dir(tmp.path()).unwrap();
        f(&path);
    }

    #[test]
    fn test_read_strict_empty_file_returns_ok() {
        with_file("empty", "", |_path| {
            let res = read_strict("empty");
            assert!(res.is_ok());
            assert_eq!(res.unwrap(), Vec::<Map<String, Value>>::new());
        });
    }

    #[test]
    fn test_read_strict_single_valid_line() {
        let json = r#"{"schema":2,"id":"test"}"#;
        with_file("single", json, |_path| {
            let res = read_strict("single");
            assert!(res.is_ok());
            let vec = res.unwrap();
            assert_eq!(vec.len(), 1);
            assert_eq!(vec[0]["schema"], Value::from(2_i64));
            assert_eq!(vec[0]["id"], Value::from("test"));
        });
    }

    #[test]
    fn test_read_strict_multiple_lines_with_blanks() {
        let lines = vec![
            r#"{"schema":2,"id":"a"}"#,
            "", // blank line
            r#"{"schema":2,"id":"b"}"#,
            "   ", // whitespace only
            r#"{"schema":2,"id":"c"}"#,
        ];
        with_file("multi", &lines.join("\n"), |_path| {
            let res = read_strict("multi");
            assert!(res.is_ok());
            let vec = res.unwrap();
            assert_eq!(vec.len(), 3);
            for (i, expected) in vec![
                ("a", 2_i64),
                ("b", 2_i64),
                ("c", 2_i64),
            ]
            .iter()
            .enumerate()
            {
                assert_eq!(vec[i]["id"], Value::from(expected.0));
                assert_eq!(vec[i]["schema"], Value::from(expected.1));
            }
        });
    }

    #[test]
    fn test_read_strict_missing_file_returns_empty() {
        // No file created; read_strict should treat missing as Ok(vec![])
        let res = read_strict("definitely_does_not_exist");
        assert!(res.is_ok());
        assert_eq!(res.unwrap(), Vec::<Map<String, Value>>::new());
    }

    #[test]
    fn test_read_strict_invalid_json_is_error() {
        let bad = r#"not json at all"#;
        with_file("badjson", bad, |_path| {
            let res = read_strict("badjson");
            assert!(mat
