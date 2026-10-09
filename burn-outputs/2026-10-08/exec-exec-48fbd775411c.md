# Burn execution exec-48fbd775411c

- ts: 2026-10-08T20:15:36Z
- lane: nvidia
- task_id: task-2ffd2353165f
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for load in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: dab783429003d542
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 23863
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-48fbd775411c"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-48fbd775411c.txt

## Output excerpt

#[cfg(test)]
mod tests_load {
    use super::*;
    use std::env;
    use std::fs;
    use std::process::ExitCode;
    use serde_json::{Map, Value};
    use tempfile::TempDir;

    fn with_ledger<F>(content: &str, mut f: F)
    where
        F: FnMut(),
    {
        let dir = TempDir::new().unwrap();
        let ledger_path = dir.path().join("ledger.json");
        fs::write(&ledger_path, content).unwrap();
        env::set_current_dir(dir.path()).unwrap();
        f();
    }

    #[test]
    fn load_empty_ledger_returns_empty_vector() {
        with_ledger("[]", || {
            assert_eq!(load().ok(), Some(vec![]));
        });
    }

    #[test]
    fn load_single_entry() {
        let entry = r#"[{ "kind": "claim", "id": "c1", "text": "hello" }]"#;
        with_ledger(entry, || {
            let res = load().expect("load failed");
            assert_eq!(res.len(), 1);
            let m = &res[0];
            assert_eq!(m.get("kind").and_then(|v| v.as_str()), Some("claim"));
            assert_eq!(m.get("id").and_then(|v| v.as_str()), Some("c1"));
            assert_eq!(m.get("text").and_then(|v| v.as_str()), Some("hello"));
        });
    }

    #[test]
    fn load_multiple_entries_boundary() {
        let entries = r#"[
            { "kind": "claim", "id": "a", "text": "x" },
            { "kind": "claim", "id": "b", "text": "y" }
        ]"#;
        with_ledger(entries, || {
            let res = load().expect("load failed");
            assert_eq!(res.len(), 2);
            assert_eq!(res[0].get("id").and_then(|v| v.as_str()), Some("a"));
            assert_eq!(res[1].get("id").and_then(|v| v.as_str()), Some("b"));
        });
    }

    #[test]
    fn load_missing_file_error() {
        let dir = TempDir::new().unwrap();
        env::set_current_dir(dir.path()).unwrap();
        match load() {
            Err(ExitCode::from(3)) => {}
            other => panic!("expected Err(ExitCode::3), got {:?}", other),
        };
    }

    #[test]
    fn load_malformed_json_error() {
        with_ledger("{ not valid json", || {
            match load() {
                Err(ExitCode::from(3)) => {}
                other => panic!("expected Err(ExitCode::3), got {:?}", other),
            };
        });
    }

    #[test]
    fn load_adversarial_large_array() {
        let mut entries = Vec::new();
        for i in 0..10_000 {
            entries.push(format!(

