# Burn execution exec-63fc4e4b8397

- ts: 2026-10-08T20:21:29Z
- lane: nvidia
- task_id: task-dcce807567fb
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for read_strict in store.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: c91877abc7f417f2
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 27142
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-63fc4e4b8397"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-63fc4e4b8397.txt

## Output excerpt

#[cfg(test)]
mod tests_read_strict {
    use super::*;
    use serde_json::{Value, Map};
    use std::fs;
    use std::env;
    use std::io::Write;

    struct DirGuard {
        original: std::path::PathBuf,
    }

    impl DirGuard {
        fn new<P: AsRef<std::path::Path>>(new_dir: P) -> Self {
            let original = env::current_dir().expect("failed to get cwd");
            env::set_current_dir(new_dir).expect("failed to set cwd");
            Self { original }
        }
    }

    impl Drop for DirGuard {
        fn drop(&mut self) {
            let _ = env::set_current_dir(&self.original);
        }
    }

    fn test_dir() -> std::path::PathBuf {
        let base = env::temp_dir();
        let id = std::process::id();
        let now = std::time::SystemTime::now()
            .duration_since(std::time::UNIX_EPOCH)
            .unwrap()
            .as_nanos();
        let dir = base.join(format!("canon_test_{}_{}", id, now));
        fs::create_dir_all(&dir).expect("failed to create test dir");
        dir
    }

    #[test]
    fn read_strict_empty_file_returns_empty_vec() {
        let dir = test_dir();
        let _guard = DirGuard::new(&dir);
        let kind = "empty_test";
        let path = dir.join(format!("{}.jsonl", kind));
        fs::File::create(&path).expect("create file")
            .sync_all()
            .expect("sync file");
        let result = read_strict(kind);
        assert!(result.is_ok());
        assert_eq!(result.unwrap(), Vec::<Map<String, Value>>::new());
    }

    #[test]
    fn read_strict_single_valid_schema2_line() {
        let dir = test_dir();
        let _guard = DirGuard::new(&dir);
        let kind = "single_valid";
        let path = dir.join(format!("{}.
