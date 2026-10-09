# Burn execution exec-0a7b9b3a6e1d

- ts: 2026-10-08T20:12:12Z
- lane: nvidia
- task_id: task-cebbf9b64ad6
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for append in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 1afff68694dc7e62
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21181
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-0a7b9b3a6e1d"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-0a7b9b3a6e1d.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_append {
    use super::*;
    use serde_json::{Map, Value};
    use std::env;
    use std::fs;
    use std::io::Write;
    use std::path::PathBuf;

    fn with_ledger_path<F>(path: &PathBuf, f: F)
    where
        F: FnOnce() -> Result<(), LedgerError>,
    {
        let _ = env::remove_var("LEDGER_PATH");
        env::set_var("LEDGER_PATH", path.to_string_lossy().as_ref());
        let _ = f();
        let _ = env::remove_var("LEDGER_PATH");
        let _ = fs::remove_file(path);
    }

    #[test]
    fn append_first_record_succeeds() {
        let dir = env::temp_dir();
        let path = dir.join("ledger_test_first");
        with_ledger_path(&path, || {
            let mut e = Map::new();
            e.insert("foo".into(), Value::String("bar".into()));
            append(e)?;
            let content = fs::read_to_string(&path)?;
            let lines: Vec<&str> = content.lines().collect();
            assert_eq!(lines.len(), 1);
            let v: Value = serde_json::from_str(lines[0]).unwrap();
            assert_eq!(v.get("foo").and_then(|v| v.as_str()), Some("bar"));
            assert!(v.get("hash").is_some());
            Ok(())
        })
        .expect("append should succeed");
    }

    #[test]
    fn append_second_record_links_to_first() {
        let dir = env::temp_dir();
        let path = dir.join("ledger_test_second");
        with_ledger_path(&path, || {
            // first record
            let mut e1 = Map::new();
            e1.insert("a".into(), Value::Number(1.into()));
            append(e1)?;
            // read first hash
            let first_line = fs::read_to_string(&path)?
                .lines()
                .next()
                .expect("first line");
            let first: Value = serde_json::from_str(first_line)?;
            let first_hash = first
                .get("hash")
                .and_then(|v| v.as_str())
                .expect("hash present")
                .to_string();

            // second record
            let mut e2 = Map::new();
            e2.insert("b".into(), Value::String("xyz".into()));
            append(e2)?;
            let content = fs::read_to_string(&path)?;
            let lines: Vec<&str> = content.lines().collect();
            assert_eq!(lines.len(), 2);
            let second: Value = serde_json::from_str(lines[1]).unwrap();
            assert_eq!(
                second.get("prev_hash").and_then(|v| v.as_str()),
                Some(first_hash.as_str())
            );
            Ok(())
        })
        .expect("append should succeed");
    }

    #[test]
    fn append_many_fields_still_works() {
        let dir = env::temp_dir();
        let path = dir.join("ledger_test_many");
        with_ledger_path(&path, || {
            let mut e = Map::new();
            for i in 0..100 {
                e.insert(format!("key_{}", i), Value::Number(i.into()));
            }
            append(e)?;
            let content = fs::read_to_
