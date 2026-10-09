# Burn execution exec-84b3910b2a55

- ts: 2026-10-08T20:26:24Z
- lane: nvidia
- task_id: task-7f7d617c4958
- kind: testgen_rs (round 2)
- objective: generate 6 unit tests for load in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 47a98d5db9b5e6e9
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18970
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-84b3910b2a55"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-84b3910b2a55.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_load {
    use super::*;
    use std::env;
    use std::fs;
    use tempfile::TempDir;
    use serde_json::{json, Value, Map};

    fn with_ledger<F>(data: &str, mut f: F)
    where
        F: FnMut(),
    {
        let dir = TempDir::new().unwrap();
        let ledger_path = dir.path().join("ledger.json");
        fs::write(&ledger_path, data).unwrap();
        env::set_var("LEDGER_PATH", ledger_path.to_str().unwrap());
        f();
        env::remove_var("LEDGER_PATH");
    }

    #[test]
    fn test_load_happy_path() {
        let data = r#"[
            {"kind": "claim", "id": "c1", "subject": "s1", "text": "t1"},
            {"kind": "proof", "id": "p1", "subject": "s2", "text": "t2"}
        ]"#;
        with_ledger(data, || {
            let res = load().unwrap();
            assert_eq!(
