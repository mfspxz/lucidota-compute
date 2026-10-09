# Burn execution exec-a46629145ba0

- ts: 2026-10-08T20:59:13Z
- lane: nvidia
- task_id: task-1fe81a09158c
- kind: testgen_rs (round 12)
- objective: generate 6 unit tests for fold in model.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 468c233e9393be10
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 29121
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-a46629145ba0"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-a46629145ba0.txt

## Output excerpt

#[cfg(test)]
mod tests_fold {
    use std::collections::{BTreeMap, HashMap};
    use crate::model::{fold, Claim, DimState, DIMS, Value};

    #[test]
    fn fold_empty_returns_ok() {
        let entries: Vec<HashMap<String, Value>> = Vec::new();
        let res = fold(&entries);
        assert!(res.is_ok());
        let claims = res.unwrap();
        assert!(claims.is_empty());
    }

    #[test]
    fn fold_single_claim_with_assertion_and_verification() {
        let mut claim = HashMap::new();
        claim.insert("kind".to_string(), Value::String("claim".into()));
        claim.insert("id".to_string(), Value::String("c1".into()));
        claim.insert("text".to_string(), Value::String("The sky is blue".into()));
        claim.insert("subject".to_string(), Value::String("weather".into()));

        let mut assertion = HashMap::new();
        assertion.insert("kind".to_string(), Value::String("assertion".into()));
        assertion.insert("claim_id".to_string(), Value::String("c1".into()));
        // assume DIMS contains "visibility"
        assertion.insert("state".to_string(), Value::String("visibility".into()));

        let mut verification = HashMap::new();
        verification.insert("kind".to_string(), Value::String("verification".into()));
        verification.insert("claim_id".to_string(), Value::String("c1".into()));
        verification.insert("state".to_string(), Value::String("visibility".into()));
        verification.insert("result".to_string(), Value::String("verified".into()));

        let entries = vec![claim, assertion, verification];
        let res = fold(&entries);
        assert!(res.is_ok());
        let claims = res.unwrap();
        assert_eq!(claims.len(), 1);
        let claim_obj = claims.get("c1").expect("claim missing");
        assert_eq!(claim_obj.id, "c1");
        assert_eq!(claim_obj.subject, "weather");
        assert_eq!(claim_obj
