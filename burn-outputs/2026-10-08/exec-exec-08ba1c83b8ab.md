# Burn execution exec-08ba1c83b8ab

- ts: 2026-10-08T21:08:57Z
- lane: nvidia
- task_id: task-69398504b356
- kind: testgen_rs (round 15)
- objective: generate 6 unit tests for fold in model.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: b9b082755ff1654a
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21527
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-08ba1c83b8ab"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-08ba1c83b8ab.txt

## Output excerpt

#[cfg(test)]
mod tests_fold {
    use super::*;
    use std::collections::{BTreeMap, HashMap};

    fn init_dims() -> BTreeMap<String, DimState> {
        let mut m = BTreeMap::new();
        for d in DIMS {
            m.insert(d.to_string(), DimState::Unknown);
        }
        m
    }

    #[test]
    fn test_fold_single_claim() {
        let mut entries = HashMap::new();
        entries.insert("kind".to_string(), json!("claim"));
        entries.insert("id".to_string(), json!("C1"));
        entries.insert("text".to_string(), json!("Some claim"));
        entries.insert("subject".to_string(), json!("S1"));
        let res = fold(&[entries]);
        assert!(res.is_ok());
        let claims = res.unwrap();
        assert_eq!(claims.len(), 1);
        let claim = claims.get("C1").unwrap();
        assert_eq!(claim.id, "C1");
        assert_eq!(claim.text, "Some claim");
        assert_eq!(claim.subject, "S1".into());
        assert_eq!(claim.dims, init_dims());
        assert!(claim.last_verification.is_empty());
    }

    #[test]
    fn test_fold_claim_with_assertion() {
        let mut claim_e = HashMap::new();
        claim_e.insert("kind".to_string(), json!("claim"));
        claim_e.insert("id".to_string(), json!("C2"));
        claim_e.insert("text".to_string(), json!("Another"));
        claim_e.insert("subject".to_string(), json!("Subj"));
        let mut assert_e = HashMap::new();
        assert_e.insert("kind".to_string(), json!("assertion"));
        assert_e.insert("claim_id".to_string(), json!("C2"));
        assert_e.insert("state".to_string(), json!("source"));
        let res = fold(&[claim_e, assert_e]);
        assert!(res.is_ok());
        let claims = res.unwrap();
        let claim = claims.get("C2").unwrap();
        assert_eq!(claim.dims.get("source").unwrap(), &DimState::Asserted);
        for d in DIMS.iter().filter(|&&s| s != "source") {
            assert_eq!(claim.dims.get(*d).unwrap(), &DimState::Unknown);
        }
    }

    #[test]
    fn test_fold_claim_with_verification_pass() {
        let mut claim_e = HashMap::new();
        claim_e.insert("kind".to_string(), json!("claim"));
        claim_e.insert("id".to_string(), json!("C3"));
        claim_e.insert("text".to_string(), json!("Text"));
        claim_e.insert("subject".to_string(), json!("Sub"));
        let mut ver_e = HashMap::new();
        ver_e.insert("kind".to_string(), json!("verification"));
        ver_e.insert("claim_id".to_string(), json!("C3"));
        ver_e.insert("state".to_string(), json!("method"));
        ver_e.insert("result".to_string(), json!("pass"));
        let res = fold(&[claim_e, ver_e]);
        assert!(res.is_ok());
        let claims = res.unwrap();
        let claim = claims.get("C3").unwrap();
        assert_eq!(claim.dims.get("method").unwrap(), &DimState::Verified);
        for d in DIMS.iter().filter(|&&s| s != "method") {
            assert_eq!(claim.dims.get(*d).unwrap(), &DimState::Unknown);
        }
    }

    #[te
