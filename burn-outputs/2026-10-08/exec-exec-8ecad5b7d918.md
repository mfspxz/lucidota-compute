# Burn execution exec-8ecad5b7d918

- ts: 2026-10-08T20:20:17Z
- lane: nvidia
- task_id: task-e445e0c8d5af
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for cmd_assert in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 8ba257a72a92897e
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 32183
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-8ecad5b7d918"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-8ecad5b7d918.txt

## Output excerpt

#[cfg(test)]
mod tests_cmd_assert {
    use super::*;
    use std::collections::BTreeMap;
    use serde_json::{json, Map, Value};

    #[test]
    fn test_assert_happy_path_with_probe_and_target() {
        let id = "claim_happy".to_string();
        let mut claim = Map::new();
        claim.insert("kind".into(), json!("claim"));
        claim.insert("id".into(), json!(id));
        assert!(ledger::append(claim).is_ok());

        let mut kv = BTreeMap::new();
        kv.insert("id".into(), id.clone());
        kv.insert("state".into(), "proven".to_string());
        kv.insert("evidence".into(), "ev_happy".to_string());
        kv.insert("probe_kind".into(), "dummy".to_string());
        kv.insert("target".into(), "target_happy".to_string());

        let res = cmd_assert(&kv);
        assert_eq!(res, ExitCode::from(0));
    }

    #[test]
    fn test_assert_missing_required_fields()
