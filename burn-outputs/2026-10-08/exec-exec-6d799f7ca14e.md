# Burn execution exec-6d799f7ca14e

- ts: 2026-10-08T20:31:06Z
- lane: nvidia
- task_id: task-57267f238196
- kind: testgen_rs (round 3)
- objective: generate 6 unit tests for read_strict in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 73d6a66c260571bc
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 24585
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-6d799f7ca14e"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-6d799f7ca14e.txt

## Output excerpt

#[cfg(test)]
mod tests_read_strict {
    use super::*;
    use std::fs;
    use std::io::Write;

    /// Helper: writes `content` to the file that `read_strict` expects for `kind`.
    /// Assumes `file_for` resolves to `./<kind>.jsonl` relative to the cwd.
    fn setup_file(kind: &str, content: &str) {
        let path = format!("./{}.jsonl", kind);
        if let Some(parent) = std::path::Path::new(&path).parent() {
            let _ = fs::create_dir_all(parent);
        }
        let mut f = fs::File::create(&path).expect("create test file");
        f.write_all(content.as_bytes()).expect("write test file");
    }

    /// Cleanup helper: removes the test file if it exists.
    fn teardown_file(kind: &str) {
        let _ = fs::remove_file(format!("./{}.jsonl", kind));
    }

    #[test]
    fn read_strict_returns_empty_for_empty_file() {
        setup_file("constitution", "");
        let res = read_strict("constitution");
        teardown_file("constitution");
        assert!(res.is_ok());
        assert_eq!(res.unwrap().len(), 0);
    }

    #[test]
    fn read_strict_parses_single_valid_line() {
        // schema‑2 is within the readable range (SCHEMA_MIN_READ..=SCHEMA)
        let line = r#"{"id":"x1","statement":"st","scope":"sc","authority":"au","enforcement_point":"ep","violation_behavior":"vb","evidence_method":"em","severity":"high","status":"active","schema":2}"#;
        setup_file("contracts", line);
        let res = read_strict("contracts");
        teardown_file("contracts");
        assert!(res.is_ok());
        let maps = res.unwrap();
        assert_eq!(maps.len(), 1);
        assert_eq!(maps[0]["id"].as_str().unwrap(), "x1");
        assert_eq!(maps[0]["schema"].as_i64().unwrap(), 2);
    }

    #[test]
    fn read_strict_skips_blank_lines_and_loads_multiple() {
        let lines = vec![
            "", // blank
            r#"{"id":"a","question":"q","decision":"d","alternatives":[],"reason":"r","evidence":[],"status":"open","schema":2}"#,
            "   ", // whitespace only
            r#"{"id":"b","question":"q2","decision":"d2","alternatives":[],"reason":"r2","evidence":[],"status":"closed","schema":2}"#,
        ];
        setup_file("decisions", lines.join("\n"));
        let res = read_strict("decisions");
        teardown_file("decisions");
        assert!(res.is_ok());
        let maps = res.unwrap();
        assert_eq!(maps.len(), 2);
        assert_eq!(maps[0]["id"].as_str().unwrap(), "a");
        assert_eq!(maps[1]["id"].as_str().unwrap(), "b");
    }

    #[test]
    fn read_strict_err_on_io_failure() {
        // Create a directory where a file is expected; reading it should fail.
        let kind = "supersessions";
        let path = format!("./{}.jsonl", kind);
        let _ = fs::create_dir_all(std::path::Path::new(&path).parent().unwrap());
        let _ = fs::create_dir(&path); // make a dir, not a file
        let res = read_strict(kind);
        let _ = fs::remove_dir(&path); // cleanup
        asser
