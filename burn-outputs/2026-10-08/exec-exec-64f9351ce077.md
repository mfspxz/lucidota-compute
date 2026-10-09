# Burn execution exec-64f9351ce077

- ts: 2026-10-08T21:15:27Z
- lane: nvidia
- task_id: task-bb66641c60f7
- kind: testgen_rs (round 17)
- objective: generate 6 unit tests for overall in model.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 6eb5195fe763f717
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=no, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21614
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-64f9351ce077"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-64f9351ce077.txt

## Output excerpt

#[cfg(test)]
mod tests_overall {
    use super::*;
    use std::collections::BTreeMap;

    #[test]
    fn all_verified_shipped() {
        let mut dims = BTreeMap::new();
        for d in &DIMS {
            dims.insert(d.to_string(), DimState::Verified);
        }
        let claim = Claim {
            id: "c1".into(),
            subject: "s".into(),
            text: "t".into(),
            dims,
            last_verification: BTreeMap::new(),
        };
        assert_eq!(claim.overall(), "SHIPPED");
    }

    #[test]
    fn any_failed_broken() {
        let mut dims = BTreeMap::new();
        for d in &DIMS {
            dims.insert(d.to_string(), DimState::Unknown);
        }
        if let Some(first) = DIMS.first() {
            dims.insert(first.to_string(), DimState::Failed);
        }
        let claim = Claim {
            id: "c2".into(),
            subject: "s".into(),
            text: "t".into(),
            dims,
            last_verification: BTreeMap::new(),
        };
        assert_eq!(claim.overall(), "BROKEN");
    }

    #[test]
    fn mixed_unknown_asserted_not_shipped() {
        let mut dims = BTreeMap::new();
        for d in &DIMS {
            dims.insert(d.to_string(), DimState::Unknown);
        }
        for (i, d) in DIMS.iter().enumerate() {
            if i % 2 == 0 {
                dims.insert(d.to_string(), DimState::Asserted);
            }
        }
        let claim = Claim {
            id: "c3".into(),
            subject: "s".into(),
            text: "t".into(),
            dims,
            last_verification: BTreeMap::new(),
        };
        assert_eq!(claim.overall(), "NOT SHIPPED");
    }

    #[test]
    fn failed_prevents_shipped() {
        let mut dims = BTreeMap::new();
        for d in &DIMS {
            dims.insert(d.to_string(), DimState::Verified);
        }
        if let Some(first) = DIMS.first() {
            dims.insert(first.to_string(), DimState::Failed);
        }
        let claim = Claim {
            id: "c4".into(),
            subject: "s".into(),
            text: "t".into(),
            dims,
            last_verification: BTreeMap::new(),
        };
        assert_ne!(claim.overall(), "SHIPPED");
        assert_eq!(claim.overall(), "BROKEN");
    }

    #[test]
    fn verified_prevents_broken() {
        let mut dims = BTreeMap::new();
        for d in &DIMS {
            dims
