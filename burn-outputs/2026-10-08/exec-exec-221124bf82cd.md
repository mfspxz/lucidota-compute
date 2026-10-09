# Burn execution exec-221124bf82cd

- ts: 2026-10-08T20:45:36Z
- lane: nvidia
- task_id: task-6f7aa23a84d6
- kind: testgen_rs (round 8)
- objective: generate 6 unit tests for read_strict in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: ae5ed38ce09ffc04
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18379
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-221124bf82cd"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-221124bf82cd.txt

## Output excerpt

#[cfg(test)]
mod tests_read_strict {
    use super::*;
    use std::fs;
    use std::env;
    use serde_json::{Value, Map};

    fn with_temp_dir<F>(f: F)
    where
        F: FnOnce(),
    {
        let temp_dir = env::temp_dir().join("ledger_test_read_strict");
        let _ = fs::remove_dir_all(&temp_dir);
        fs::create_dir_all(&temp_dir).unwrap();
        let _ = env::set_current_dir(&temp_dir);
        f();
        let _ = env::set_current_dir(env::temp_dir());
        let _ = fs::remove_dir_all(&temp_dir);
    }

    #[test]
    fn reads_strict_returns_empty_when_file_missing() {
        with_temp_dir(|| {
            let result = read_strict().expect("should succeed");
            assert!(result.is_empty());
        });
    }

    #[test]
    fn reads_strict_single_valid_entry() {
        with_temp_dir(|| {
            let entry = r#"{"schema":1,"hash":"foo"}"#;
            fs::write("ledger.jsonl", format!("{}\n", entry)).unwrap();
            let result = read_strict().expect("should succeed");
            assert_eq!(result.len(), 1);
            let map = &result[0];
            assert_eq!(map.get("schema").and_then(|v| v.as_i64()), Some(1));
            assert_eq!(map.get("hash").and_then(|v| v.as_str()), Some("foo"));
        });
    }

    #[test]
    fn reads_strict_multiple_valid_entries() {
        with_temp_dir(|| {
            let lines = vec![
                r#"{"schema":1,"hash":"a"}"#,
                r#"{"schema":1,"hash":"b"}"#,
                r#"{"schema":1,"hash":"c"}"#,
            ];
            let content = lines.join("\n") + "\n";
            fs::write("ledger.jsonl", content).unwrap();
            let result = read_strict().expect("should succeed");
            assert_eq!(result.len(), 3);
            for
