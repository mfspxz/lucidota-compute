# Burn execution exec-06988cdb9de3

- ts: 2026-10-08T20:45:53Z
- lane: nvidia
- task_id: task-e2c6bf28c8d5
- kind: testgen_rs (round 8)
- objective: generate 6 unit tests for load in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 780615707507a5b7
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 24586
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-06988cdb9de3"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-06988cdb9de3.txt

## Output excerpt

#[cfg(test)]
mod tests_load {
    use super::*;
    use std::env;
    use std::fs;
    use tempfile::TempDir;

    /// Helper to temporarily set LEDGER_PATH env var and run a thunk.
    fn with_ledger<F>(content: &str, f: F) -> Result<Vec<Map<String, Value>>, ExitCode>
    where
        F: FnOnce() -> Result<Vec<Map<String, Value>>, ExitCode>,
    {
        let tmp = TempDir::new().unwrap();
        let ledger_path = tmp.path().join("ledger.json");
        fs::write(&ledger_path, content).expect("write ledger file");
        env::set_var("LEDGER_PATH", ledger_path.to_str().unwrap());
        let result = f();
        // Remove the env var to avoid leaking to other tests (not strictly required).
        env::remove_var("LEDGER_PATH");
        result
    }

    #[test]
    fn load_empty_ledger_returns_ok_empty_vec() {
        let res = with_ledger("[]", || load());
        assert!(res.is_ok());
        let vec = res.unwrap();
        assert!(vec.is_empty());
    }

    #[test]
    fn load_single_valid_entry() {
        let entry = r#"[{"kind":"claim","id":"abc","subject":"sub","text":"txt"}]"#;
        let res = with_ledger(entry, || load());
        assert!(res.is_ok());
        let vec = res.unwrap();
        assert_eq!(vec.len(), 1);
        let m = &vec[0];
        assert_eq!(m.get("kind").and_then(|v| v.as_str()), Some("claim"));
        assert_eq!(m.get("id").and_then(|v| v.as_str()), Some("abc"));
        assert_eq!(m.get("subject").and_then(|v| v.as_str()), Some("sub"));
        assert_eq!(m.get("text").and_then(|v| v.as_str()), Some("txt"));
    }

    #[test]
    fn load_boundary_large_array() {
        let mut entries = Vec::new();
        for i in 0..1000 {
            entries.push(format!(r#"{{"kind":"claim","id":"{i}","subject":"s","text":"t"}}"#));
        }
        let content = format!("[{}]", entries.join(","));
        let res = with_ledger(&content, || load());
        assert!(res.is_ok());
        let vec = res.unwrap();
        assert_eq!(vec.len(), 1000);
    }

    #[test]
    fn load_file_not_found_returns_err_exitcode3() {
        env::remove_var("LEDGER_PATH");
        let res = load();
        assert!(res.is_err());
        match res.err().unwrap() {
            ExitCode { code } => assert_eq!(code, 3),
        }
    }

    #[test]
    fn load_malformed_json_returns_err_exitcode3() {
        let tmp = TempDir::new().unwrap();
        let ledger_path
