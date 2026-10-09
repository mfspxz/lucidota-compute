# Burn execution exec-81ce3625be3d

- ts: 2026-10-08T20:49:46Z
- lane: nvidia
- task_id: task-fe4765311918
- kind: testgen_rs (round 9)
- objective: generate 6 unit tests for read_strict in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 9722e33dfd5717e3
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 74653
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-81ce3625be3d"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-81ce3625be3d.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_read_strict {
    use super::*;
    use std::fs;
    use std::env;
    use std::path::PathBuf;
    use serde_json::{Value, Map};

    /// RAII guard to temporarily set an environment variable.
    struct EnvGuard {
        var: &'static str,
        prev: Option<String>,
    }

    impl EnvGuard {
        fn new(var: &'static str, value: &str) -> Self {
            let prev = env::var(var).ok();
            env::set_var(var, value);
            Self { var, prev }
        }
    }

    impl Drop for EnvGuard {
        fn drop(&mut self) {
            match self.prev.take() {
                Some(v) => env::set_var(self.var, v),
                None => env::remove_var(self.var),
            }
        }
    }

    /// Returns a temporary file path inside a temp directory.
    fn temp_ledger_path() -> PathBuf {
        let dir = tempfile::tempdir().expect("create temp dir");
        dir.path().join("ledger")
    }

    #[test]
    fn test_read_strict_empty_file_returns_empty_vec() {
        let ledger = temp_ledger_path();
        fs::write(&ledger, b"").expect("write empty file");
        let _guard = EnvGuard::new("PL_LEDGER_PATH", ledger.to_str().unwrap());

        let result = read_strict().expect("read_strict should succeed");
        assert!(result.is_empty(), "empty ledger yields empty vector");
    }

    #[test]
    fn test_read_strict_genesis_only() {
        let ledger = temp_ledger_path();
        let genesis = r#"{"schema":1,"hash":"0000000000000000000000000000000000000000000000000000000000000000"}"#;
        fs::write(&ledger, format!("{}\n", genesis)).expect("write genesis line");
        let _guard = EnvGuard::new("PL_LEDGER_PATH", ledger.to_str().unwrap());

        let result = read_strict().expect("read_strict should succeed");
        assert_eq!(result.len(), 1, "should have one entry");
        let obj = &result[0];
        assert_eq!(obj.get("schema").and_then(Value::as_i64), Some(1));
        assert_eq!(
            obj.get("hash").and_then(Value::as_str),
            Some("0000000000000000000000000000000000000000000000000000000000000000")
        );
    }

    #[test]
    fn test_read_strict_multiple_valid_lines() {
        let ledger = temp_ledger_path();
        let lines = vec![
            r#"{"schema":1,"hash":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"}"#,
            r#"{"schema":1,"hash":"bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"}"#,
            r#"{"schema":1,"hash":"cccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccc"}"#,
        ];
        let content = lines.join("\n") + "\n";
        fs::write(&ledger, content).expect("write multiple lines");
        let _guard = EnvGuard::new("PL_LEDGER_PATH", ledger.to_str().unwrap());

        let result = read_strict().expect("read_strict should succeed");
        assert_eq!(result.len(), lines.len());
        for (i, obj) in result.iter().enumerate() {
            assert_eq!(obj.get("sc
