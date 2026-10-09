# Burn execution exec-a6e03c0a557d

- ts: 2026-10-08T20:26:18Z
- lane: nvidia
- task_id: task-b23fd61eb0e0
- kind: testgen_rs (round 2)
- objective: generate 6 unit tests for append in ledger.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: da763108890e303f
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21011
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-a6e03c0a557d"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-a6e03c0a557d.txt

## Output excerpt

Internal reasoning: plan to create six tests covering happy path (genesis, multiple appends, field preservation), error paths (IO failure due to directory, corrupt JSON line), and adversarial test (caller-supplied hash overridden). Use temporary directory and env::set_current_dir for isolation. Use std::fs, std::env, serde_json::{Map, Value}. Import crate items via super::*.

```rust
#[cfg(test)]
mod tests_append {
    use super::*;
    use serde_json::{Map, Value};
    use std::env;
    use std::fs;
    use std::io::{self, Write};
    use std::path::{Path, PathBuf};

    /// Returns a guard that restores the original current directory on drop.
    struct DirGuard {
        original: PathBuf,
    }

    impl DirGuard {
        fn new<P: AsRef<Path>>(temp: P) -> io::Result<Self> {
            let original = env::current_dir()?;
            env::set_current_dir(temp)?;
            Ok(Self { original })
        }
    }

    impl Drop for DirGuard {
        fn drop(&mut self) {
            let _ = env::set_current_dir(&self.original);
        }
    }

    /// Creates a temporary directory, sets it as cwd, and returns a guard.
    fn with_temp_dir<F>(mut f: F) -> io::Result<()>
    where
        F: FnMut(&DirGuard) -> io::Result<()>,
    {
        let temp_dir = env::temp_dir().join(format!(
            "ledger_test_{}",
            std::process::id()
        ));
        fs::create_dir_all(&temp_dir)?;
        let _guard = DirGuard::new(&temp_dir)?;
        f(&_guard)
    }

    fn genesis_line() -> String {
        // Re-use the crate's GENESIS constant if available; otherwise fallback.
        // Assuming GENESIS is a &str constant in the crate.
        extern crate lucidota_proof_ledger;
        lucidota_proof_ledger::GENESIS.to_string()
    }

    #[test]
    fn test_append_genesis() {
        with_temp_dir(|_guard| {
            let mut e = Map::new();
            e.insert("test".into(), Value::Bool(true));
            append(e).expect("append should succeed");

            let content = fs::read_to_string(ledger_path()).expect("ledger readable");
            let lines: Vec<&str> = content.lines().collect();
            assert_eq!(lines.len(), 1);
            // line should be valid JSON and contain our test field
            let v: Value = serde_json::from_str(lines[0]).expect("valid JSON");
            assert_eq!(v.get("test"), Some(&Value::Bool(true)));
            Ok(())
        })
        .expect("test harness");
    }

    #[test]
    fn test_append_multiple() {
        with_temp_dir(|_guard| {
            // first record
            let mut e1 = Map::new();
            e1.insert("a".into(), Value::Number(1.into()));
            append(e1).expect("first append");
            // second record
            let mut e2 = Map::new();
            e2.insert("b".into(), Value::Number(2.into()));
            append(e2).expect("second append");

            let content = fs::read_to_string(ledger_path()).expect("ledger readable");
            let line
