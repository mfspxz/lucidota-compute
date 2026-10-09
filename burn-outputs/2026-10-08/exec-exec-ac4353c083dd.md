# Burn execution exec-ac4353c083dd

- ts: 2026-10-08T20:33:00Z
- lane: nvidia
- task_id: task-4c29bcb092f4
- kind: testgen_rs (round 4)
- objective: generate 6 unit tests for append in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 637fab57d090d6fb
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 35300
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-ac4353c083dd"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-ac4353c083dd.txt

## Output excerpt

#[cfg(test)]
mod tests_append {
    use super::*;
    use std::collections::HashMap;
    use std::env;
    use std::fs;
    use std::io::{self, Write};
    use std::path::PathBuf;
    use serde_json::{json, Map, Value};

    fn with_ledger<F>(mut f: F)
    where
        F: FnMut(PathBuf),
    {
        let dir = env::temp_dir();
        let path = dir.join("test_ledger.txt");
        let _ = fs::remove_file(&path);
        env::set_var("LEDGER_PATH", &path);
        f(path.clone());
        env::remove_var("LEDGER_PATH");
        let _ = fs::remove_file(&path);
    }

    #[test]
    fn append_first_record_after_genesis() {
        with_ledger(|path| {
            let mut e = Map::new();
            e.insert("test".into(), json!(true));
            assert!(append(e).is_ok());

            let content = fs::read_to_string(&path).expect("read ledger");
            let lines: Vec<&str> = content.lines().collect();
            assert_eq!(lines.len(), 2); // genesis + our record
            let genesis: Value = serde_json::from_str(lines[0]).expect("genesis json");
            assert_eq!(genesis.get("schema"), Some(&json!(0)));
            let record: Value = serde_json::from_str(lines[1]).expect("record json");
            assert_eq!(record.get("test"), Some(&json!(true)));
            assert_eq!(record.get("schema"), Some(&json!(1)));
            assert_eq!(record.get("actor"), Some(&json!("lucidota")));
            // hash should be present and match recomputed hash (without hash field)
            let mut record_no_hash = record.clone();
            record_no_hash.remove("hash");
            let expected_hash = canon::hash_record(&Value::Object(record_no_hash))
                .expect("hash record");
            assert_eq!(record.get("hash").and_then(|v| v.as_str()), Some(&expected_hash));
        });
    }

    #[test]
    fn append_many_records_boundary() {
        with_ledger(|path| {
            for i in 0..1_000 {
                let mut e = Map::new();
                e.insert("seq".into(), json!(i));
                assert!(append(e).is_ok(), "failed at {}", i);
            }
            let content = fs::read_to_string(&path).expect("read ledger");
            let lines: Vec<&str> = content.lines().filter(|l| !l.trim().is_empty()).collect();
            assert_eq!(lines.len(), 1_001); // genesis + 1000 records
            // last line should have seq = 999
            let last: Value = serde_json::from_str(lines.last().expect("last line"))
                .expect("last json");
            assert_eq!(last.get("seq"), Some(&json!(999)));
        });
    }

    #[test]
    fn append_observed_at_default() {
        with_ledger(|path| {
            let mut e = Map::new();
            e.insert("foo".into(), json!(bar));
            assert!(append(e).is_ok());

            let content = fs::read_to_string(&path).expect("read ledger");
            let lines: Vec<&str> = content.lines().collect();
            let record: Value = serde_json::from_st
