# Burn execution exec-c0ca22a57950

- ts: 2026-10-08T20:23:24Z
- lane: nvidia
- task_id: task-59e471dbb260
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for cmd_claim in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: b0da91021feb571b
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 27642
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-c0ca22a57950"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-c0ca22a57950.txt

## Output excerpt

#[cfg(test)]
mod tests_cmd_claim {
    use super::*;
    use std::collections::BTreeMap;
    use std::env;
    use std::fs;
    use std::path::{Path, PathBuf};

    fn with_temp_dir<F>(mut f: F)
    where
        F: FnMut(&Path),
    {
        let temp_dir = env::temp_dir().join(format!("test_ledger_{}", rand::random::<u32>()));
        fs::create_dir_all(&temp_dir).expect("create temp dir");
        let cur = env::current_dir().expect("get cwd");
        env::set_current_dir(&temp_dir).expect("set cwd");
        let res = f(&temp_dir);
        env::set_current_dir(cur).expect("restore cwd");
        let _ = fs::remove_dir_all(&temp_dir);
    }

    fn write_ledger(content: &str) {
        fs::write("ledger.json", content).expect("write ledger");
    }

    #[test]
    fn happy_path_claim_new_id() {
        with_temp_dir(|_| {
            write_ledger("[]");
            let mut kv = BTreeMap::new();
            kv.insert("id".into(), "claim1".into());
            kv.insert("text".into(), "hello".into());
            kv.insert("subject".into(), "demo".into());
            assert_eq!(cmd_claim(&kv), ExitCode::from(0));
        });
    }

    #[test]
    fn happy_path_claim_existing_same_text() {
        with_temp_dir(|_| {
            write_ledger(r#"[{"kind":"claim","id":"dup","subject":"s","text":"t"}]"#);
            let mut kv = BTreeMap::new();
            kv.insert("id".into(), "dup".into());
            kv.insert("text".into(), "t".into());
            kv.insert("subject".into(), "s".into());
            assert_eq!(cmd_claim(&kv), ExitCode::from(0));
        });
    }

    #[test]
    fn happy_path_claim_boundary_empty_text() {
        with_temp_dir(|_| {
            write_ledger("[]");
            let mut kv = BTreeMap::new();
            kv.insert("id".into(), "empty".into());
            kv.insert("text".into(), "".into());
            kv.insert("subject".into(), "sub".into());
            assert_eq!(cmd_claim(&kv), ExitCode::from(0));
        });
    }

    #[test]
    fn error_path_missing_id() {
        with_temp_dir(|_| {
            write_ledger("[]");
            let mut kv = BTreeMap::new();
            kv.insert("text".into(), "x".into());
            assert_eq!(cmd_claim(&kv), ExitCode::from(2));
        });
    }

    #[test
