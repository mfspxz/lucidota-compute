# Burn execution exec-4efe20c249fe

- ts: 2026-10-08T21:08:34Z
- lane: nvidia
- task_id: task-ed3d354dcff1
- kind: testgen_rs (round 15)
- objective: generate 6 unit tests for append in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 397c6e3cbd965caa
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 22061
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-4efe20c249fe"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-4efe20c249fe.txt

## Output excerpt

#[cfg(test)]
mod tests_append {
    use super::*;
    use std::collections::HashMap;
    use std::env;
    use std::fs;
    use std::io::{self, Write};
    use std::path::{Path, PathBuf};
    use serde_json::{json, Value};

    fn with_temp_dir<F>(fnc: F)
    where
        F: FnOnce(&Path),
    {
        let temp = env::temp_dir();
        let dir = temp.join(format!(
            "test_ledger_{}_{}",
            std::process::id(),
            rand::random::<u64>()
        ));
        fs::create_dir_all(&dir).expect("create temp dir");
        let _ = env::set_current_dir(&dir);
        fnc(&dir);
        let _ = env::set_current_dir(temp);
        let _ = fs::remove_dir_all(dir);
    }

    #[test]
    fn test_append_first_record() {
        with_temp_dir(|_dir| {
            let mut e = Map::new();
            e.insert("foo".into(), json!("bar"));
            assert!(append(e).is_ok());
            let content = fs::read_to_string("ledger.log").expect("read ledger");
            let lines: Vec<_> = content.lines().collect();
            assert_eq!(lines.len(), 1);
            let v: Value = serde_json::from_str(&lines[0]).expect("parse line");
            assert_eq!(v.get("foo").unwrap(), &json!("bar"));
            assert_eq!(
                v.get("prev_hash").unwrap(),
                &json!(crate::ledger::GENESIS)
            );
            assert!(v.get("hash").is_some());
        });
    }

    #[test]
    fn test_append_chain_prev_hash() {
        with_temp_dir(|_dir| {
            let mut e1 = Map::new();
            e1.insert("a".into(), json!(1));
            assert!(append(e1).is_ok());

            let mut e2 = Map::new();
            e2.insert("b".into(), json!(2));
            assert!(append(e2).is_ok());

            let content = fs::read_to_string("ledger.log").expect("read ledger");
            let lines: Vec<_> = content.lines().collect();
            assert_eq!(lines.len(), 2);
            let first: Value = serde_json::from_str(&lines[0]).expect("parse first");
            let second: Value = serde_json::from_str(&lines[1]).expect("parse second");
            let first_hash = first.get("hash").and_then(|v| v.as_str()).unwrap();
            assert_eq!(
                second.get("prev_hash").unwrap(),
                &json!(first_hash)
            );
        });
    }

    #[test]
    fn test_append_observed_at_default() {
        with_temp_dir(|_dir| {
            let mut e = Map::new();
            e.insert("note".into(), json!("test"));
            assert!(append(e).is_ok());
            let line = fs::read_to_string("ledger.log")
                .expect("read ledger")
                .lines()
                .next()
                .expect("at least one line")
                .to_string();
            let v: Value = serde_json::from_str(&line).expect("parse");
            assert!(v.get("observed_at").is_some());
            assert!(v.get("recorded_at").is_some());
            // observed_at and recorded_at should be equa
