# Burn execution exec-003cffaeb460

- ts: 2026-10-08T20:23:01Z
- lane: nvidia
- task_id: task-809e3b5e3251
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for read_strict in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: aaffef0302be8973
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 20014
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-003cffaeb460"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-003cffaeb460.txt

## Output excerpt

#[cfg(test)]
mod tests_read_strict {
    use super::*;
    use std::fs;
    use std::io::{self, Write};
    use std::path::PathBuf;

    /// Helper: temporarily override the ledger file path.
    /// Assumes `ledger_path()` reads from the environment variable `PL_LEDGER_PATH`
    /// if set; otherwise it returns a default path. We set the var, run the test,
    /// then restore the previous value.
    fn with_ledger<F>(mut f: F)
    where
        F: FnMut(&PathBuf) -> Result<(), LedgerError>,
    {
        let tmp_dir = env::temp_dir();
        let file_name = format!(
            "pl_test_{}_{}",
            std::process::id(),
            std::time::SystemTime::now()
                .duration_since(std::time::UNIX_EPOCH)
                .unwrap()
                .as_nanos()
        );
        let path = tmp_dir.join(file_name);
        // Set env var for the duration of the closure.
        let prev = env::var("PL_LEDGER_PATH").ok();
        env::set_var("PL_LEDGER_PATH", &path);
        let res = f(&path);
        // Restore previous env var.
        if let Some(v) = prev {
            env::set_var("PL_LEDGER_PATH", v);
        } else {
            env::remove_var("PL_LEDGER_PATH");
        // Ignore cleanup errors; best effort.
        let _ = fs::remove_file(&path);
        res.expect("test failed");
    }

    #[test]
    fn read_strict_empty_file_returns_ok_empty() {
        with_ledger(|_| {
            // Ensure file does not exist.
            Ok(())
        });
        assert_eq!(read_strict().unwrap(), Vec::<Map<String, Value>>::new());
    }

    #[test]
    fn read_strict_single_valid_entry() {
        with_ledger(|path| {
            let mut m = Map::new();
            m.insert("schema".to_string(), Value::from(1));
            m.insert("hash".to_string(), Value::String("genesis".to_string()));
            let line = serde_json::to_string(&m).unwrap();
            let mut f = fs::File::create(path)?;
            writeln!(f, "{}", line)?;
            Ok(())
        });
        let out = read_strict().unwrap();
        assert_eq!(out.len(), 1);
        assert_eq!(out[0]["schema"], Value::from(1));
        assert_eq!(out[0]["hash"], Value::String("genesis".to_string()));
    }

    #[test]
    fn read_strict_multiple_valid_entries() {
        with_ledger(|path| {
            let mut lines = Vec::new();
            for i in 0..3 {
                let mut m = Map::new();
                m.insert("schema".to_string(), Value::from(1));
                m.insert("hash".to_string(), Value::String(format!("hash{}", i)));
                lines.push(serde_json::to_string(&m).unwrap());
            }
            let mut f = fs::File::create(path)?;
            for line in lines {
                writeln!(f, "{}", line)?;
            }
            Ok(())
        });
        let out = read_strict().unwrap();
        assert_eq!(out.len(), 3);
        for (i, entry) in out.iter().enumerate() {
            assert_eq!(entry["schema"], Value::from(1));
