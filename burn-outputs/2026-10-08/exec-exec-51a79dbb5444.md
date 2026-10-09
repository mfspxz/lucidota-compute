# Burn execution exec-51a79dbb5444

- ts: 2026-10-08T20:58:56Z
- lane: nvidia
- task_id: task-9909a2b74028
- kind: testgen_rs (round 12)
- objective: generate 6 unit tests for cmd_claim in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: ee285a00f37031d7
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 22412
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-51a79dbb5444"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-51a79dbb5444.txt

## Output excerpt

#[cfg(test)]
mod tests_cmd_claim {
    use super::*;
    use std::collections::BTreeMap;
    use std::env;
    use std::fs;
    use std::io::{self, Write};
    use serde_json::{Map, Value};

    fn with_temp_dir<F>(mut f: F)
    where
        F: FnMut(&std::path::Path),
    {
        let temp_dir = env::temp_dir()
            .join(format!("test_ledger_{}", uuid::Uuid::new_v4()));
        fs::create_dir_all(&temp_dir).expect("create temp dir");
        let _guard = env::set_current_dir(&temp_dir);
        f(&temp_dir);
        let _ = env::set_current_dir(env::temp_dir());
        let _ = fs::remove_dir_all(temp_dir);
    }

    fn init_ledger() {
        // Ensure ledger file starts empty
        if fs::metadata("ledger.json").is_ok() {
            let _ = fs::remove_file("ledger.json");
        }
    }

    #[test]
    fn happy_path_claim_new() {
        with_temp_dir(|_| {
            init_ledger();
            let mut kv = BTreeMap::new();
            kv.insert("id".into(), "claim1".into());
            kv.insert("text".into(), "First claim".into());
            kv.insert("subject".into(), "foo".into());
            assert_eq!(cmd_claim(&kv), ExitCode::from(0));
            // verify ledger contains the claim
            let data = fs::read_to_string("ledger.json").expect("ledger file");
            let vec: Vec<Map<String, Value>> = serde_json::from_str(&data).expect("valid JSON");
            assert_eq!(vec.len(), 1);
            let entry = &vec[0];
            assert_eq!(entry.get("kind").and_then(|v| v.as_str()), Some("claim"));
            assert_eq!(entry.get("id").and_then(|v| v.as_str()), Some("claim1"));
            assert_eq!(entry.get("text").and_then(|v| v.as_str()), Some("First claim"));
        });
    }

    #[test]
    fn happy_path_claim_duplicate_same_text() {
        with_temp_dir(|_| {
            init_ledger();
            // pre‑existing claim
            let mut kv = BTreeMap::new();
            kv.insert("id".into(), "dup".into());
            kv.insert("text".into(), "same text".into());
            kv.insert("subject".into(), "bar".into());
            assert_eq!(cmd_claim(&kv), ExitCode::from(0));
            // duplicate with same text
            let mut kv2 = BTreeMap::new();
            kv2.insert("id".into(), "dup".into());
            kv2.insert("text".into(), "same text".into());
            kv2.insert("subject".into(), "baz".into());
            assert_eq!(cmd_claim(&kv2), ExitCode::from(0));
            // ledger should still have exactly one entry
            let data = fs::read_to_string("ledger.json").expect("ledger file");
            let vec: Vec<Map<String, Value>> = serde_json::from_str(&data).expect("valid JSON");
            assert_eq!(vec.len(), 1);
        });
    }

    #[test]
    fn boundary_path_empty_id() {
        with_temp_dir(|_| {
            init_ledger();
            let mut kv = BTreeMap::new();
            kv.insert("id".into(), "".into());
            kv.insert("text".into(), "what
