# Burn execution exec-8f55aca4f0c7

- ts: 2026-10-08T20:29:58Z
- lane: nvidia
- task_id: task-396408a6523e
- kind: testgen_rs (round 3)
- objective: generate 6 unit tests for append in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: a2b46bfbd9ffe26a
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 47137
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-8f55aca4f0c7"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-8f55aca4f0c7.txt

## Output excerpt

#[cfg(test)]
mod tests_append {
    use super::*;
    use std::env;
    use std::fs;
    use std::io::{self, Write};
    use std::path::{Path, PathBuf};
    use std::time::{SystemTime, UNIX_EPOCH};

    fn temp_dir() -> PathBuf {
        let now = SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .unwrap()
            .as_nanos();
        env::temp_dir().join(format!("ledger_test_{}", now))
    }

    fn with_ledger<F>(mut f: F)
    where
        F: FnMut(&Path),
    {
        let dir = temp_dir();
        let _ = fs::remove_dir_all(&dir);
        fs::create_dir_all(&dir).expect("create temp dir");
        let _ = env::set_current_dir(&dir);
        f(&dir);
        let _ = env::set_current_dir(env::temp_dir());
        let _ = fs::remove_dir_all(&dir);
    }

    #[test]
    fn test_append_genesis() {
        with_ledger(|dir| {
            // Ensure no ledger file exists
            let ledger_path = dir.join("ledger.jsonl");
            assert!(!ledger_path.exists());

            let mut e = serde_json::Map::new();
            e.insert("test".into(), serde_json::Value::Bool(true));
            assert!(append(e).is_ok());

            let content = fs::read_to_string(&ledger_path).expect("read ledger");
            let lines: Vec<&str> = content.lines().collect();
            assert_eq!(lines.len(), 1);
            let v: serde_json::Value = serde_json::from_str(lines[0]).expect("parse line");
            let obj = v.as_object().expect("object");
            assert_eq!(obj.get("prev_hash").and_then(|v| v.as_str()), Some(GENESIS.as_str()));
            assert!(obj.get("hash").and_then(|v| v.is_string()).is_some());
            assert_eq!(obj.get("test").and_then(|v| v.as_bool()), Some(true));
        });
    }

    #[test]
    fn test_append_multiple() {
        with_ledger(|dir| {
            let mut first = serde_json::Map::new();
            first.insert("a".into(), serde_json::Value::Number(1.into()));
            assert!(append(first).is_ok());

            let mut second = serde_json::Map::new();
            second.insert("b".into(), serde_json::Value::Number(2.into()));
            assert!(append(second).is_ok());

            let ledger_path = dir.join("ledger.jsonl");
            let content = fs::read_to_string(&ledger_path).expect("read ledger");
            let lines: Vec<&str> = content.lines().collect();
            assert_eq!(lines.len(), 2);
            let first_v: serde_json::Value = serde_json::from_str(lines[0]).expect("parse first");
            let second_v: serde_json::Value = serde_json::from_str(lines[1]).expect("parse second");
            let first_hash = first_v
                .get("hash")
                .and_then(|v| v.as_str())
                .expect("first hash");
            let second_prev = second_v
                .get("prev_hash")
                .and_then(|v| v.as_str())
                .expect("second prev_hash");
            assert_eq!(second_prev, first_hash);
        });
    }

   
