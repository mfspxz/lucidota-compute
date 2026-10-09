# Burn execution exec-6a7a1b69022a

- ts: 2026-10-08T20:36:10Z
- lane: nvidia
- task_id: task-19bfa9238389
- kind: testgen_rs (round 5)
- objective: generate 6 unit tests for cmd_claim in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 1d67fd247e8ee370
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19514
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-6a7a1b69022a"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-6a7a1b69022a.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_cmd_claim {
    use super::*;
    use std::collections::BTreeMap;
    use std::env;
    use std::fs;
    use std::path::PathBuf;

    fn init_ledger() -> PathBuf {
        let path = PathBuf::from("./test_ledger.json");
        let _ = fs::remove_file(&path);
        fs::File::create(&path).expect("create test ledger");
        env::set_var("LEDGER_PATH", path.to_str().unwrap());
        path
    }

    #[test]
    fn test_claim_new_success() {
        let _ledger = init_ledger();
        let mut kv = BTreeMap::new();
        kv.insert("id".into(), "alice123".into());
        kv.insert("subject".into(), "math".into());
        kv.insert("text".into(), "I proved Pythagoras".into());
        kv.insert("tags".into(), "math,geometry".into());
        let code = cmd_claim(&kv);
        assert_eq!(code, ExitCode::from(0));
    }

    #[test]
    fn test_claim_duplicate_same_text() {
        let _ledger = init_ledger();
        let id = "dup1";
        let text = "same text";
        {
            let mut kv = BTreeMap::new();
            kv.insert("id".into(), id.into());
            kv.insert("subject".into(), "x".into());
            kv.insert("text".into(), text.into());
            assert_eq!(cmd_claim(&kv), ExitCode::from(0));
        }
        {
            let mut kv = BTreeMap::new();
            kv.insert("id".into(), id.into());
            kv.insert("subject".into(), "y".into());
            kv.insert("text".into(), text.into());
            assert_eq!(cmd_claim(&kv), ExitCode::from(0));
        }
    }

    #[test]
    fn test_claim_empty_id_error() {
        let _ledger = init_ledger();
        let mut kv = BTreeMap::new();
        kv.insert("id".into(), "".into());
        kv.insert("subject".into(), "s".into());
        kv.insert("
