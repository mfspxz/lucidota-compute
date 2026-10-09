# Burn execution exec-22241ea191b4

- ts: 2026-10-08T21:05:43Z
- lane: nvidia
- task_id: task-3a31ad8d1700
- kind: testgen_rs (round 14)
- objective: generate 6 unit tests for fold in model.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 1d7b3fb8960e3a57
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 25766
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-22241ea191b4"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-22241ea191b4.txt

## Output excerpt

#[cfg(test)]
mod tests_fold {
    use super::*;
    use serde_json::Value;
    use std::collections::BTreeMap;

    #[test]
    fn test_fold_single_claim_success() {
        // Happy path: single claim entry
        let mut m = Map::new();
        m.insert("kind".to_string(), Value::String("claim".to_string()));
        m.insert("id".to_string(), Value::String("c1".to_string()));
        m.insert("text".to_string(), Value::String("hello".to_string()));
        m.insert("subject".to_string(), Value::String("s1".to_string()));
        let entries = vec![m];
        let res = fold(&entries);
        assert!(res.is_ok());
        let claims = res.unwrap();
        assert_eq!(claims.len(), 1);
        let claim = claims.get("c1").unwrap();
        assert_eq!(claim.text, "hello");
        assert_eq!(claim.subject, "s1");
        // all dimensions start Unknown
        for d in &DIMS {
            assert_eq!(claim.dims.get(*d), Some(&DimState::Unknown));
        }
        // Check: function returns Ok(BTreeMap) with correct claim fields
    }

    #[test]
    fn test_fold_claim_then_assertion_updates_dim() {
        // Happy path: claim then assertion moves Unknown -> Asserted
        let mut claim_m = Map::new();
        claim_m.insert("kind".to_string(), Value::String("claim".to_string()));
        claim_m.insert("id".to_string(), Value::String("c1".to_string()));
        claim_m.insert("text".to_string(), Value::String("t".to_string()));
        claim_m.insert("subject".to_string(), Value::String("sub".to_string()));
        let mut assert_m = Map::new();
        assert_m.insert("kind".to_string(), Value::String("assertion".to_string()));
        assert_m.insert("claim_id".to_string(), Value::String("c1".to_string()));
        assert_m.insert("state".to_string(), Value::String(DIMS[0].to_string())); // first dimension
        let entries = vec![claim_m, assert_m];
        let res = fold(&entries);
        assert!(res.is_ok());
        let claims = res.unwrap();
        let claim = claims.get("c1").unwrap();
        assert_eq!(claim.dims.get(DIMS[0]), Some(&DimState::Asserted));
        // other dimensions remain Unknown
        for d in &DIMS[1..] {
            assert_eq!(claim.dims.get(*d), Some(&DimState::Unknown));
        }
        // Check: assertion only updates Unknown dimension to Asserted
    }

    #[test]
    fn test_fold_duplicate_claim_same_id_different_text_err() {
        // Error path: duplicate claim id with different text
        let mut m1 = Map::new();
        m1.insert("kind".to_string(), Value::String("claim".to_string()));
        m1.insert("id".to_string(), Value::String("c1".to_string()));
        m1.insert("text".to_string(), Value::String("first".to_string()));
        m1.insert("subject".to_string(), Value::String("s".to_string()));
        let mut m2 = Map::new();
        m2.insert("kind".to_string(), Value::String("claim".to_string()));
        m2.insert("id".to_string(), Value::String("c1".to_string()));
        m2.inse
