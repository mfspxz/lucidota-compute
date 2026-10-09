# Burn execution exec-721abcbc20ec

- ts: 2026-10-08T20:52:23Z
- lane: nvidia
- task_id: task-6936f08c1b7a
- kind: testgen_rs (round 10)
- objective: generate 6 unit tests for load in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 3dfc7ee0bec0e446
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 26068
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-721abcbc20ec"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-721abcbc20ec.txt

## Output excerpt

#[cfg(test)]
mod tests_load {
    use super::*;
    use std::collections::BTreeMap;
    use std::env;
    use std::fs;
    use std::io::Write;
    use std::path::PathBuf;
    use serde_json::{json, Value};

    /// Helper: temporarily set LEDGER_PATH env var to a file containing `json_data`.
    /// If `json_data` is None, the file is removed (simulating missing ledger).
    fn with_ledger<F>(json_data: Option<String>, mut f: F)
    where
        F: FnMut() -> Result<Vec<Map<String, Value>>, ExitCode>,
    {
        let tmp_dir = env::temp_dir().join(format!(
            "ledger_test_{}",
            std::time::SystemNow::now()
                .duration_since(std::time::UNIX_EPOCH)
                .unwrap()
                .as_nanos()
        ));
        fs::create_dir_all(&tmp_dir).unwrap();
        let ledger_path = tmp_dir.join("ledger.json");

        if let Some(data) = json_data {
            let mut f = fs::File::create(&ledger_path).unwrap();
            f.write_all(data.as_bytes()).unwrap();
            env::set_var("LEDGER_PATH", ledger_path.to_string_lossy());
        } else {
            // Ensure the variable is unset / points to non‑existent file.
            env::remove_var("LEDGER_PATH");
        }

        let result = f();

        // Cleanup
        let _ = fs::remove_dir_all(tmp_dir);
        env::remove_var("LEDGER_PATH");
        // Propagate result
        std::mem::forget(result); // avoid early drop; actual value used by caller
    }

    #[test]
    fn load_empty_ledger_returns_ok_empty_vec() {
        with_ledger(Some("[]".to_string()), || {
            let res = load();
            assert!(res.is_ok());
            assert_eq!(res.unwrap(), Vec::<Map<String, Value>>::new());
            Ok(())
        });
    });

    #[test]
    fn load_single_entry_ledger_returns_ok_vec() {
        let entry = json!({
            "kind": "claim",
            "id": "abc123",
            "subject": "test",
            "text": "hello",
            "tags": ["foo","bar"]
        });
        let data = format!("[{}]", entry);
        with_ledger(Some(data), || {
            let res = load();
            assert!(res.is_ok());
            let vec = res.unwrap();
            assert_eq!(vec.len(), 1);
            assert_eq!(vec[0].get("kind
