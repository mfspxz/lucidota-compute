# Burn execution exec-5e968928b24a

- ts: 2026-10-08T20:26:15Z
- lane: nvidia
- task_id: task-d25e4be2f131
- kind: testgen_rs (round 2)
- objective: generate 6 unit tests for read_strict in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 4d3731e00e6c2122
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21284
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-5e968928b24a"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-5e968928b24a.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_read_strict {
    use super::*;
    use std::collections::HashMap;
    use std::env;
    use std::fs::{self, OpenOptions};
    use std::io::Write;
    use std::path::Path;

    fn with_temp_dir<F>(mut f: F)
    where
        F: FnMut(&Path),
    {
        let temp_dir = env::temp_dir().join(format!(
            "ledger_test_{}",
            uuid::Uuid::new_v4().to_simple()
        ));
        fs::create_dir_all(&temp_dir).expect("create temp dir");
        let _guard = env::set_current_dir(&temp_dir).expect("set cwd");
        f(&temp_dir);
        let _ = env::set_current_dir(env::temp_dir()); // best‑effort reset
        let _ = fs::remove_dir_all(&temp_dir);
    }

    #[test]
    fn test_read_strict_empty_file_returns_empty_vec() {
        with_temp_dir(|dir| {
            let ledger_path = dir.join("ledger");
            fs::File::create(&ledger_path).unwrap();
            let res = read_strict().expect("read_strict should succeed");
            assert!(res.is_empty());
        });
    }

    #[test]
    fn test_read_strict_single_valid_genesis_line() {
        with_temp_dir(|dir| {
            let ledger_path = dir.join("ledger");
            let line = r#"{"schema":1,"hash":"genesis","prev":"0"}"#;
            fs::write(&ledger_path, format!("{}\n", line)).unwrap();
            let mut expected = HashMap::new();
            expected.insert("schema".into(), serde_json::Value::Number(1.into()));
            expected.insert("hash".into(), serde_json::Value::String("genesis".into()));
            expected.insert("prev".into(), serde_json::Value::String("0".into()));
            let res = read_strict().expect("read_strict should succeed");
            assert_eq!(res.len(), 1);
            assert_eq!(res[0], expected);
        });
    }

    #[test]
    fn test_read_strict_multiple_valid_lines() {
        with_temp_dir(|dir| {
            let ledger_path = dir.join("ledger");
            let lines = vec![
                r#"{"schema":1,"hash":"a","prev":"0"}"#,
                r#"{"schema":1,"hash":"b","prev":"a"}"#,
                r#"{"schema":1,"hash":"c","prev":"b"}"#,
            ];
            let content = lines.join("\n") + "\n";
            fs::write(&ledger_path, content).unwrap();
            let mut expected_vec = Vec::new();
            for (i, line) in lines.iter().enumerate() {
                let mut m = HashMap::new();
                m.insert("schema".into(), serde_json::Value::Number((i + 1).into()));
                m.insert("hash".into(), serde_json::Value::String(format!("{}", b'a' as char + i as u8)));
                m.insert(
                    "prev".into(),
                    serde_json::Value::String(if i == 0 { "0".into() } else { format!("{}", b'a' as char + (i - 1) as u8) }),
                );
                expected_vec.push(m);
            }
            let res = read_strict().expect("read_strict should succeed");
            assert_eq!(res, expected_vec);
        });
    }

   
