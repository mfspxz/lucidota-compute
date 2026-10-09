# Burn execution exec-43b9d260ecb6

- ts: 2026-10-08T20:42:38Z
- lane: nvidia
- task_id: task-016deeb15a93
- kind: testgen_rs (round 7)
- objective: generate 6 unit tests for load in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 5861be43d92bc52e
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 23642
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-43b9d260ecb6"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-43b9d260ecb6.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_load {
    use super::*;
    use serde_json::{Map, Value, json};
    use std::env;
    use std::fs;
    use std::io::{self, Write};

    fn with_ledger<F>(contents: &str, mut f: F)
    where
        F: FnMut() -> Result<Map<String, Value>, ExitCode>,
    {
        let temp_dir = env::temp_dir();
        let file_path = temp_dir.join(format!("ledger_{}.json", uuid::Uuid::new_v4()));
        fs::write(&file_path, contents).expect("write ledger file");
        env::set_var("LEDGER_PATH", file_path.to_string_lossy().as_ref());
        let _ = f();
        env::remove_var("LEDGER_PATH");
        let _ = fs::remove_file(file_path);
    }

    #[test]
    fn load_empty_ledger_returns_ok_empty_vec() {
        with_ledger("[]", || {
            let res = load();
            assert!(res.is_ok());
            let vec = res.expect("load succeeded");
            assert!(vec.is_empty());
            Ok(())
        })
        .expect("test harness");
    }

    #[test]
    fn load_single_entry_returns_ok_vec_with_entry() {
        let entry = json!({
            "kind": "claim",
            "id": "test-id",
            "subject": "test-subject",
            "text": "test-text"
        });
        with_ledger(&format!("[{}]", entry), || {
            let res = load();
            assert!(res.is_ok());
            let vec = res.expect("load succeeded");
            assert_eq!(vec.len(), 1);
            assert_eq!(vec[0]["kind"], json!("claim"));
            assert_eq!(vec[0]["id"], json!("test-id"));
            assert_eq!(vec[0]["subject"], json!("test-subject"));
            assert_eq!(vec[0]["text"], json!("test-text"));
            Ok(())
        })
        .expect("test harness");
    }

    #[test]
    fn load_many_entries_boundary() {
        let mut entries = Vec::new();
        for i in 0..1000 {
            entries.push(json!({
                "kind": "claim",
                "id": format!("id-{}", i),
                "subject": format!("subject-{}", i),
                "text": format!("text-{}", i),
                "extra": i
            }));
        }
        let json = serde_json::to_string(&entries).expect("serialize entries");
        with_ledger(&json, || {
            let res = load();
            assert!(res.is_ok());
            let vec = res.expect("load succeeded");
            assert_eq!(vec.len(), 1000);
            for (i, v) in vec.iter().enumerate() {
                assert_eq!(v["id"], json!(format!("id-{}", i)));
            }
            Ok(())
        })
        .expect("test harness");
    }

    #[test]
    fn load_missing_file_returns_err_exitcode_3() {
        env::remove_var("LEDGER_PATH");
        let res = load();
        assert!(res.is_err());
        assert_eq!(res.err(), Some(ExitCode::from(3)));
    }

    #[test]
    fn load_malformed_json_returns_err_exitcode_3() {
        with_ledger("{ not valid json", || {
            let res = load();
            assert!(res.is_err());
            asser
