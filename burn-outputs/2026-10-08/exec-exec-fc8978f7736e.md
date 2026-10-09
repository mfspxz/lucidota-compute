# Burn execution exec-fc8978f7736e

- ts: 2026-10-08T20:20:09Z
- lane: nvidia
- task_id: task-f69f2b59ba7c
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for cmd_claim in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: ffc81f5f2e5100f9
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 25940
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-fc8978f7736e"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-fc8978f7736e.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_cmd_claim {
    use super::*;
    use std::collections::BTreeMap;
    use std::fs::{self, OpenOptions, Permissions};
    use std::io::Write;
    use std::path::Path;
    use std::process::ExitCode;

    fn setup_ledger() -> std::io::Result<()> {
        let mut f = OpenOptions::new()
            .create(true)
            .write(true)
            .truncate(true)
            .open("ledger.json")?;
        f.write_all(b"[]")?;
        Ok(())
    }

    fn cleanup_ledger() {
        let _ = fs::remove_file("ledger.json");
    }

    #[test]
    fn test_claim_happy_path_new_id() {
        let _ = cleanup_ledger();
        let _ = setup_ledger();
        let mut kv = BTreeMap::new();
        kv.insert("id".to_string., "claim1".to_string());
        kv.insert("text".to_string(), "some text".to_string());
        let code = cmd_claim(&kv);
        assert_eq!(code, ExitCode::from(0));
        cleanup_ledger();
    }

    #[test]
    fn test_claim_boundary_empty_id() {
        let _ = cleanup_ledger();
        let _ = setup_ledger();
        let mut kv = BTreeMap::new();
        kv.insert("id".to_string(), "".to_string());
        kv.insert("text".to_string(), "any".to_string());
        let code = cmd_claim(&kv);
        assert_eq!(code, ExitCode::from(2));
        cleanup_ledger();
    }

    #[test]
    fn test_claim_duplicate_same_text() {
        let _ = cleanup_ledger();
        let _ = setup_ledger();
        let mut kv = BTreeMap::new();
        kv.insert("id".to_string(), "dup".to_string());
        kv.insert("text".to_string(), "same".to_string());
        // first claim
        assert_eq!(cmd_claim(&kv), ExitCode::from(0));
        // duplicate with same text
        assert_eq!(cmd_claim(&kv), ExitCode::from(0));
        cleanup_ledger();
    }

    #[test]
    fn test_claim_duplicate_different_text() {
        let _ = cleanup_ledger();
        let _ = setup_ledger();
        let mut kv = BTreeMap::new();
        kv.insert("id".to_string(), "dup2".to_string());
        kv.insert("text".to_string(), "first".to_string());
        assert_eq!(cmd_claim(&kv), ExitCode::from(0));
        kv.insert("text".to_string(), "second".to_string());
        assert_eq!(cmd_claim(&kv), ExitCode::from(4));
        cleanup_ledger();
    }

    #[test]
    fn test_claim_ledger_append_failure() {
        let _ = cleanup_ledger();
        let _ = setup_ledger();
        // make ledger file read‑only so append fails
        let _ = OpenOptions::new()
            .write(true)
            .truncate(true)
            .open("ledger.json")
            .unwrap()
            .write_all(b"[]")
            .unwrap();
        let mut perms = fs::metadata("ledger.json").unwrap().permissions();
        perms.set_readonly(true);
        fs::set_permissions("ledger.json", perms).unwrap();

        let mut kv = BTreeMap::new();
        kv.insert("id".to_string(), "fail".to_string());
        kv.insert("text".to_string(), "txt".to_string());
        let 
