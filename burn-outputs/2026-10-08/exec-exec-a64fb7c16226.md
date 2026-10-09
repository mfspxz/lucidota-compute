# Burn execution exec-a64fb7c16226

- ts: 2026-10-08T20:39:26Z
- lane: nvidia
- task_id: task-057a0ff1578c
- kind: testgen_rs (round 6)
- objective: generate 6 unit tests for cmd_assert in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 27e93dbfa6956568
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18462
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-a64fb7c16226"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-a64fb7c16226.txt

## Output excerpt

#[cfg(test)]
mod tests_cmd_assert {
    use super::*;
    use std::collections::BTreeMap;
    use std::env;
    use std::fs;
    use std::io::{self, Write};
    use std::path::PathBuf;

    struct DirGuard {
        original: PathBuf,
    }
    impl DirGuard {
        fn new() -> Self {
            let original = env::current_dir().expect("cwd");
            Self { original }
        }
    }
    impl Drop for DirGuard {
        fn drop(&mut self) {
            let _ = env::set_current_dir(&self.original);
        }
    }

    fn with_temp_dir<F>(mut f: F)
    where
        F: FnMut(PathBuf),
    {
        let _g = DirGuard::new();
        let temp = env::temp_dir()
            .join(format!("test_{}", std::process::id()));
        fs::create_dir_all(&temp).unwrap();
        env::set_current_dir(&temp).unwrap();
        f(temp);
    }

    fn make_claim_file(id: &str) {
        let claim = serde_json::json!({
            "kind": "claim",
            "id": id,
        });
        let ledger = vec![claim];
        let data = serde_json::to_string(&ledger).unwrap();
        fs::write("ledger.json", data).expect("write ledger");
    }

    #[test]
    fn happy_basic() {
        with_temp_dir(|dir| {
            let id = "claim1";
            make_claim_file(id);
            let mut kv = BTreeMap::new();
            kv.insert("id".into(), id.into());
            kv.insert("state".into(), model::DIMS[0].to_string());
            kv.insert("evidence".into(), "ev1".into());
            assert_eq!(cmd_assert(&kv), ExitCode::from(0));
        });
    }

    #[test]
    fn happy_with_probe() {
        with_temp_dir(|dir| {
            let id = "claim2";
            make_claim_file(id);
            let mut kv = BTreeMap::new();
            kv.insert("id".into(), id.into());
            kv.insert("state".into(), model::DIMS[0].to_string());
            kv.insert("evidence".into(), "ev2".into());
            kv.insert("probe_kind".into(), "echo".into());
            kv.insert("probe_input".into(), "hi".into());
            assert_eq!(cmd_assert(&kv), ExitCode::from(0));
        });
    }

    #[test]
    fn happy_with_target() {
        with_temp_dir(|dir| {
            let id = "claim3";
            make_claim_file(id);
            let mut kv = BTreeMap::new();
            kv.insert("id".into(), id.into());
            kv.insert("state".into(), model::DIMS[0].to_string());
            kv.insert("evidence".into(), "ev3".into());
            kv.insert("target".into(), "node42".into());
            assert_eq!(cmd_assert(&kv), ExitCode::from(0));
        });
    }

    #[test]
    fn error_missing_fields() {
        with_temp_dir(|_| {
            let mut kv = BTreeMap::new();
            kv.insert("id".into(), "".into());
            kv.insert("state".into(), model::DIMS[0].to_string());
            kv.insert("evidence".into(), "ev".into());
            assert_eq!(cmd_assert(&kv), ExitCode::from(2));
        });
    }

    #[test]
    fn error_bad_state() {
     
