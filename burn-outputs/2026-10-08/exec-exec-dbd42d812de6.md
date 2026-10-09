# Burn execution exec-dbd42d812de6

- ts: 2026-10-08T20:39:12Z
- lane: nvidia
- task_id: task-81b4f49808b3
- kind: testgen_rs (round 6)
- objective: generate 6 unit tests for read_strict in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 5b121f8ff0a3c958
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 22864
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-dbd42d812de6"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-dbd42d812de6.txt

## Output excerpt

#[cfg(test)]
mod tests_read_strict {
    use super::*;
    use serde_json::{Map, Value};
    use std::fs;
    use std::io::Write;
    use std::env;

    fn with_ledger<F, R>(content: &str, f: F) -> R
    where
        F: FnOnce() -> R,
    {
        let temp_dir = env::temp_dir();
        let ledger_path = temp_dir.join("ledger.jsonl");
        let mut file = fs::File::create(&ledger_path).expect("create ledger file");
        file.write_all(content.as_bytes()).expect("write to ledger");
        let _ = env::set_current_dir(&temp_dir);
        let result = f();
        let _ = fs::remove_file(&ledger_path);
        result
    }

    #[test]
    fn test_read_strict_empty_file_returns_empty() {
        with_ledger("", || {
            let res = read_strict().expect("read_strict failed");
            assert!(res.is_empty());
        });
    }

    #[test]
    fn test_read_strict_single_valid_line() {
        let line = r#"{"schema":1,"foo":"bar"}"#;
        with_ledger(line, || {
            let res = read_strict().expect("read_strict failed");
            assert_eq!(res.len(), 1);
            let map = &res[0];
            assert_eq!(map.get("schema").and_then(|v| v.as_i64()), Some(1));
            assert_eq!(map.get("foo").and_then(|v| v.as_str()), Some("bar"));
        });
    }

    #[test]
    fn test_read_strict_multiple_lines_with_trailing_newline() {
        let content = r#"{"schema":1,"a":1}
{"schema":1,"b":2}
"#;
        with_ledger(content, || {
            let res = read_strict().expect("read_strict failed");
            assert_eq!(res.len(), 2);
            assert_eq!(res[0].get("a").and_then(|v| v.as_i64()), Some(1));
            assert_eq!(res[1].get("b").and_then(|v| v
