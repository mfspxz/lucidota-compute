# Burn execution exec-d09f34a99fad

- ts: 2026-10-08T20:36:25Z
- lane: nvidia
- task_id: task-dd2b1fd0c368
- kind: testgen_rs (round 5)
- objective: generate 6 unit tests for cmd_assert in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: c474990a0d9ce5ae
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 32298
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-d09f34a99fad"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-d09f34a99fad.txt

## Output excerpt

#[cfg(test)]
mod tests_cmd_assert {
    use super::*;
    use std::collections::BTreeMap;
    use std::env;
    use std::fs;
    use std::process;

    fn set_up_ledger(entries: Vec<Map>) {
        let dir = env::temp_dir().join(format!("test_ledger_{}", process::id()));
        let _ = fs::create_dir_all(&dir);
        let _ = env::set_current_dir(&dir);
        let content = serde_json::to_string_pretty(&entries).expect("serialize");
        fs::write("ledger.json", content).expect("write ledger");
    }

    #[test]
    fn test_happy_minimal() {
        let id = "claim_a";
        set_up_ledger(vec![{
            let mut m = Map::new();
            m.insert("kind".into(), json!("claim"));
            m.insert("id".into(), json!(id));
            m.insert("state".into(), json!("proven"));
            m.insert("evidence".into(), json!("ev"));
            m
        }]);
        let mut kv = BTreeMap::new();
        kv.insert("id".to_string(), id.to_string());
        kv.insert("state".to_string(), model::DIMS[0].to_string());
        kv.insert("evidence".to_string(), "ev".to_string());
        assert_eq!(cmd_assert(&kv), ExitCode::from(0));
    }

    #[test]
    fn test_happy_with_probe_and_target() {
        let id = "claim_b";
        set_up_ledger(vec![{
            let mut m = Map::new();
            m.insert("kind".into(), json!("claim"));
            m.insert("id".into(), json!(id));
            m.insert("state".into(), json!("proven"));
            m.insert("evidence".into(), json!("ev"));
            m
        }]);
        let mut kv = BTreeMap::new();
        kv.insert("id".to_string(), id.to_string());
        kv.insert("state".to_string(), model::DIMS[0].to_string());
        kv.insert("evidence".to_string(), "ev".to_string());
        kv.insert("probe_kind".to_string(), "test".to_string());
        kv.insert("target".to_string(),
