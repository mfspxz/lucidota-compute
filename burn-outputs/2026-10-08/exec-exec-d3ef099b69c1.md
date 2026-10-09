# Burn execution exec-d3ef099b69c1

- ts: 2026-10-08T20:19:51Z
- lane: nvidia
- task_id: task-0d79f63819a3
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for append in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 1cec1c86141db967
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 20661
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-d3ef099b69c1"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-d3ef099b69c1.txt

## Output excerpt

#[cfg(test)]
mod tests_append {
    use super::{append, LedgerError, GENESIS};
    use std::collections::HashMap;
    use std::env;
    use std::fs;
    use std::io::{self, Write};
    use serde_json::{json, Value};

    /// Set the LEDGER_PATH env var to `path` for the duration of `f`.
    fn with_ledger_path<F>(path: &std::path::Path, mut f: F) -> Result<(), LedgerError>
    where
        F: FnMut() -> Result<(), LedgerError>,
    {
        env::set_var("LEDGER_PATH", path);
        let result = f();
        env::remove_var("LEDGER_PATH");
        result
    }

    /// Helper to build a basic record map.
    fn base_record() -> HashMap<String, Value> {
        let mut m = HashMap::new();
        m.insert("actor".into(), json!("lucidota"));
        m
    }

    #[test]
    fn test_append_genesis() {
        let temp_dir = env::temp_dir();
        let ledger_file = temp_dir.join("ledger_genesis.txt");
        let _ = fs::remove_file(&ledger_file);
        with_ledger_path(&ledger_file, || {
            let mut e = base_record();
            // actor already present, but we keep it
            append(e)?;
            // verify file content
            let content = fs::read_to_string(&ledger_file)
                .map_err(|e| LedgerError::Io(e.to_string()))?;
            let lines: Vec<&str> = content.lines().collect();
            assert_eq!(lines.len(), 1);
            let line = lines[0].trim();
            let v: Value = serde_json::from_str(line)
                .map_err(|e| LedgerError::Corrupt {
                    line: 1,
                    msg: format!("invalid JSON: {}", e),
                })?;
            assert_eq!(v.get("schema").and_then(|v| v.as_u64()), Some(super::SCHEMA));
            assert_eq!(
                v.get("prev_hash").and_then(|v| v.as_str()),
                Some(&GENESIS.to_string())
            );
            assert!(v.get("observed_at").is_some());
            assert!(v.get("recorded_at").is_some());
            assert_eq!(v.get("actor").and_then(|v| v.as_str()), Some("lucidota"));
            assert!(v.get("hash").is_some());
            Ok(())
        })
        .expect("append should succeed");
    }

    #[test]
    fn test_append_multiple() {
        let temp_dir = env::temp_dir();
        let ledger_file = temp_dir.join("ledger_multi.txt");
        let _ = fs::remove_file(&ledger_file);
        with_ledger_path(&ledger_file, || {
            // first record
            let mut e1 = base_record();
            e1.insert("foo".into(), json!("bar"));
            append(e1.clone())?;
            // second record
            let mut e2 = base_record();
            e2.insert("baz".into(), json!(42));
            append(e2)?;
            // read back
            let content = fs::read_to_string(&ledger_file)
                .map_err(|e| LedgerError::Io(e.to_string()))?;
            let lines: Vec<&str> = content.lines().collect();
            assert_eq!(lines.len(), 2);
            let v1: Value = serde_json::fro
