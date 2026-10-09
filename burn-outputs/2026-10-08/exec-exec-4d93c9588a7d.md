# Burn execution exec-4d93c9588a7d

- ts: 2026-10-08T20:15:24Z
- lane: nvidia
- task_id: task-e63326d94b23
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for read_strict in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: fb37bea5c3eada55
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 23633
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-4d93c9588a7d"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-4d93c9588a7d.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_read_strict {
    use super::*;
    use std::env;
    use std::fs;
    use std::io::{self, Write};
    use std::process;
    use serde_json::{Value, Map};

    /// Helper: create a temporary directory, set it as cwd, and return a cleanup guard.
    struct TempDirGuard {
        original_dir: env::VarErrorOr<String>,
    }

    impl TempDirGuard {
        fn new() -> io::Result<Self> {
            let original = env::current_dir().ok().and_then(|p| p.into_os_string().into_string().ok());
            let tmp_dir = env::temp_dir().join(format!("ledger_test_{}", process::id()));
            fs::create_dir_all(&tmp_dir)?;
            env::set_current_dir(&tmp_dir)?;
            Ok(Self {
                original_dir: original.map_or(Err(env::VarError::NotPresent), Ok),
            })
        }
    }

    impl Drop for TempDirGuard {
        fn drop(&mut self) {
            if let Ok(original) = &self.original_dir {
                let _ = env::set_current_dir(original);
            }
        }
    }

    #[test]
    fn test_empty_ledger_returns_empty_vec() {
        let _guard = TempDirGuard::new().expect("setup temp dir");
        assert_eq!(read_strict().expect("read_strict should succeed"), Vec::<Map<String, Value>>::new());
    }

    #[test]
    fn test_single_valid_entry() {
        let _guard = TempDirGuard::new().expect("setup temp dir");
        let entry = r#"{"schema":1,"hash":"abc","data":{}}"#;
        fs::write("ledger.jsonl", format!("{}\n", entry)).expect("write ledger");
        let mut expected = Map::new();
        expected.insert("schema".into(), Value::Number(1.into()));
        expected.insert("hash".into(), Value::String("abc".into()));
        expected.insert("data".into(), Value::Object(Map::new()));
        assert_eq!(read_strict().expect("read_strict should succeed"), vec![expected]);
    }

    #[test]
    fn test_multiple_valid_entries() {
        let _guard = TempDirGuard::new().expect("setup temp dir");
        let line1 = r#"{"schema":1,"hash":"first","n":0}"#;
        let line2 = r#"{"schema":1,"hash":"second","n":1}"#;
        fs::write("ledger.jsonl", format!("{}\n{}\n", line1, line2)).expect("write ledger");
        let mut e1 = Map::new();
        e1.insert("schema".into(), Value::Number(1.into()));
        e1.insert("hash".into(), Value::String("first".into()));
        e1.insert("n".into(), Value::Number(0.into()));
        let mut e2 = Map::new();
        e2.insert("schema".into(), Value::Number(1.into()));
        e2.insert("hash".into(), Value::String("second".into()));
        e2.insert("n".into(), Value::Number(1.into()));
        assert_eq!(
            read_strict().expect("read_strict should succeed"),
            vec![e1, e2]
        );
    }

    #[test]
    fn test_missing_newline_error() {
        let _guard = TempDirGuard::new().expect("setup temp dir");
        let line = r#"{"schema":1,"hash":"x"}"#; // no trailing newline
        fs::write("ledger.jsonl", line).expec
