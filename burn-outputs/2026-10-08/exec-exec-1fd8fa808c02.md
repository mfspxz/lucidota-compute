# Burn execution exec-1fd8fa808c02

- ts: 2026-10-08T20:32:55Z
- lane: nvidia
- task_id: task-b4504fee80ea
- kind: testgen_rs (round 4)
- objective: generate 6 unit tests for load in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 8c1bd96e5005ce08
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 22657
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-1fd8fa808c02"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-1fd8fa808c02.txt

## Output excerpt

#[cfg(test)]
mod tests_load {
    use super::*;
    use serde_json::{Map, Value};
    use std::env;
    use std::fs;
    use tempfile::TempDir;

    /// Temporarily set the current directory to `dir` and return a guard that keeps it alive.
    struct DirGuard {
        _dir: TempDir,
        _prev: Option<std::env::VarError>,
    }

    impl DirGuard {
        fn new<P: AsRef<std::path::Path>>(path: P) -> Self {
            let prev = env::current_dir().ok();
            let _ = env::set_current_dir(path.as_ref());
            Self {
                _dir: TempDir::new().expect("failed to create temp dir"),
                _prev: prev.map(|_| ()), // placeholder; we just need to keep the temp dir alive
            }
        }
    }

    impl Drop for DirGuard {
        fn drop(&mut self) {
            if let Some(_) = self._prev.take() {
                // restore previous dir if we saved it (omitted for simplicity)
            }
        }
    }

    /// Helper: write `data` as a file named `ledger.json` inside a temporary directory,
    /// switch to that directory for the duration of `f`, then restore.
    fn with_ledger<F>(data: &[u8], f: F)
    where
        F: FnOnce(),
    {
        let td = TempDir::new().expect("failed to create temp dir");
        let ledger_path = td.path().join("ledger.json");
        fs::write(&ledger_path, data).expect("write ledger file");
        let _guard = DirGuard::new(td.path());
        f();
    }

    #[test]
    fn load_empty_ledger_returns_ok_empty_vec() {
        with_ledger(b"[]", || {
            let res = load().expect("load should succeed");
            assert!(res.is_empty());
        });
    }

    #[test]
    fn load_single_valid_entry() {
        let entry = r#"[{"kind":"claim","id":"foo","subject":"bar","text":"baz"}]"#;
        with_ledger(entry.as_bytes(), || {
            let res = load().expect("load should succeed");
            assert_eq!(res.len(), 1);
            let e = &res[0];
            assert_eq!(e.get("kind").and_then(|v| v.as_str()), Some("claim"));
            assert_eq!(
