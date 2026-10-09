# Burn execution exec-0995ff61f808

- ts: 2026-10-08T20:35:59Z
- lane: nvidia
- task_id: task-c15021d4a9cd
- kind: testgen_rs (round 5)
- objective: generate 6 unit tests for append in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: dfd1e4197e6ac236
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 20928
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-0995ff61f808"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-0995ff61f808.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_append {
    use super::*;
    use serde_json::{Value, Map};
    use std::collections::HashMap;
    use std::env;
    use std::fs::{self, OpenOptions};
    use std::io::{self, Write};
    use std::path::{Path, PathBuf};
    use std::sync::{Arc, Barrier};
    use std::thread;
    use std::time::Duration;

    fn with_ledger_path<F>(path: PathBuf, f: F)
    where
        F: FnOnce() -> Result<(), LedgerError>,
    {
        let _ = env::set_var("LEDGER_PATH", path.to_string_lossy().as_ref());
        let _ = f();
        let _ = env::remove_var("LEDGER_PATH");
    }

    fn init_ledger_file<P: AsRef<Path>>(path: P) {
        let _ = fs::remove_file(&path);
        let _ = OpenOptions::new()
            .create(true)
            .write(true)
            .open(&path)
            .and_then(|mut f| f.write_all(b""));
    }

    #[test]
    fn happy_path_append_genesis() {
        let dir = env::temp_dir();
        let path = dir.join(format!("ledger_genesis_{}.jsonl", uuid::Uuid::new_v4()));
        init_ledger_file(&path);
        with_ledger_path(path.clone(), || {
            let mut e: Map<String, Value> = Map::new();
            e.insert("foo".into(), Value::String("bar".into()));
            append(e)?;
            let content = fs::read_to_string(&path)?;
            let lines: Vec<&str> = content.lines().collect();
            assert_eq!(lines.len(), 1);
            let v: Value = serde_json::from_str(lines[0])?;
            assert_eq!(v.get("foo").and_then(|v| v.as_str()), Some("bar"));
            assert!(v.get("hash").is_some());
            Ok(())
        })
        .expect("append should succeed");
        let _ = fs::remove_file(path);
    }

    #[test]
    fn happy_path_append_multiple() {
        let dir = env::temp_dir();
        let path = dir.join(format!("ledger_multi_{}.jsonl", uuid::Uuid::new_v4()));
        init_ledger_file(&path);
        with_ledger_path(path.clone(), || {
            let mut first = Map::new();
            first.insert("a".into(), Value::Number(1.into()));
            append(first)?;
            let mut second = Map::new();
            second.insert("b".into(), Value::String("x".into()));
            append(second)?;
            let content = fs::read_to_string(&path)?;
            let lines: Vec<&str> = content.lines().collect();
            assert_eq!(lines.len(), 2);
            let v1: Value = serde_json::from_str(lines[0])?;
            let v2: Value = serde_json::from_str(lines[1])?;
            let hash1 = v1.get("hash").and_then(|v| v.as_str()).unwrap();
            let prev2 = v2.get("prev_hash").and_then(|v| v.as_str()).unwrap();
            assert_eq!(hash1, prev2);
            Ok(())
        })
        .expect("append should succeed");
        let _ = fs::remove_file(path);
    }

    #[test]
    fn boundary_test_large_record() {
        let dir = env::temp_dir();
        let path = dir.join(format!("ledger_large_{}.jsonl", uuid::Uuid::new_v4()));
        init_ledger
