# Burn execution exec-a210c5d4aee6

- ts: 2026-10-08T20:29:56Z
- lane: nvidia
- task_id: task-9a7801bdec8b
- kind: testgen_rs (round 3)
- objective: generate 6 unit tests for cmd_assert in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 63a7f64de20fa8ee
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 30349
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-a210c5d4aee6"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-a210c5d4aee6.txt

## Output excerpt

#[cfg(test)]
mod tests_cmd_assert {
    use super::*;
    use std::collections::BTreeMap;
    use std::process::ExitCode;

    fn make_base_kv(id: &str, state: &str, evidence: &str) -> BTreeMap<String, String> {
        let mut kv = BTreeMap::new();
        kv.insert("id".to_string(), id.to_string());
        kv.insert("state".to_string(), state.to_string());
        kv.insert("evidence".to_string(), evidence.to_string());
        kv
    }

    #[test]
    fn happy_path_valid_assertion() {
        // Arrange: ensure a claim exists
        let claim_id = "claim-ok";
        let state = model::DIMS[0];
        let evidence = "ev-ok";
        let mut kv = make_base_kv(claim_id, state, evidence);
        // Insert a matching claim entry so the orphan check passes
        let _ = ledger::append({
            let mut m = Map::new();
            m.insert("kind".into(), json!("claim"));
            m.insert("id".into(), json!(claim_id));
            m
        });
        // Act
        let res = cmd_assert(&kv);
        // Assert
        assert_eq!(res, ExitCode::from(0));
    }

    #[test]
    fn happy_path_with_optional_probe() {
        let claim_id = "claim-probe";
        let state = model::DIMS[1];
        let evidence = "ev-probe";
        let mut kv = make_base_kv(claim_id, state, evidence);
        kv.insert("probe_kind".to_string(), "tls".to_string());
        kv.insert("probe_target".to_string(), "example.com".to_string());
        // Ensure claim exists
        let _ = ledger::append({
            let mut m = Map::new();
            m.insert("kind".into(), json!("claim"));
            m.insert("id".into(), json!(claim_id));
            m
        });
        let res = cmd_assert(&kv);
        assert_eq!(res, ExitCode::from(0));
    }

    #[test]
    fn happy_path_with_target() {
        let claim_id = "claim-target";
        let state = model::DIMS[2];
        let evidence = "ev-target";
        let mut kv = make_base_kv(claim_id, state, evidence);
        kv.insert("target".to_string(), "some-target".to_string());
        // Ensure claim exists
        let _ = ledger::append({
            let mut m = Map::new();
            m.insert("kind".into(), json!("claim"));
            m.insert("id".into(), json!(claim_id));
            m
        });
        let res = cmd_assert(&kv);
        assert_eq!(res, ExitCode::from(0));
    }

    #[test]
    fn error_missing_required_field() {
        let mut kv = BTreeMap::new();
        kv.insert("id".to_string(), "".to_string()); // empty id
        kv.insert("state".to_string(), model::DIMS[0].to_string());
        kv.insert("evidence".to_string(), "ev".to_string());
        let res = cmd_assert(&kv);
        assert_eq!(res, ExitCode::from(2));
    }

    #[test]
    fn error_invalid_state() {
        let kv = make_base_kv("id1", "not-a-state", "ev1");
        let res = cmd_assert(&kv);
        assert_eq!(res, ExitCode::from(2));
    }

    #[test]
    fn adversarial_extra_long_and_special_keys() {
     
