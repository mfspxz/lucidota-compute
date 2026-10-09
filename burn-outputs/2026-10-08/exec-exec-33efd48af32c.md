# Burn execution exec-33efd48af32c

- ts: 2026-10-08T20:33:00Z
- lane: nvidia
- task_id: task-a082d67709a8
- kind: testgen_rs (round 4)
- objective: generate 6 unit tests for overall in model.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 8e4c6bb5dda5e4bd
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14432
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-33efd48af32c"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-33efd48af32c.txt

## Output excerpt

#[cfg(test)]
mod tests_overall {
    use super::super::model::{Claim, DimState, DIMS};
    use std::collections::BTreeMap;

    #[test]
    fn overall_all_verified_shipped() {
        let mut dims = BTreeMap::new();
        for d in DIMS {
            dims.insert(d.to_string(), DimState::Verified);
        }
        let claim = Claim {
            id: "c1".to_string(),
            subject: "subj".into(),
            text: "txt".to_string(),
            dims,
            last_verification: BTreeMap::new(),
        };
        assert_eq!(claim.overall(), "SHIPPED");
    }

    #[test]
    fn overall_any_failed_broken() {
        let mut dims = BTreeMap::new();
        for d in DIMS {
            dims.insert(d.to_string(), DimState::Unknown);
        }
        // inject a single Failed
        if let Some(first) = DIMS.first() {
            dims.insert(first.to_string(), DimState::Failed);
        }
        let claim = Claim {
            id: "c2".to_string(),
            subject: "subj".into(),
            text: "txt".to_string(),
            dims,
            last_verification: BTreeMap::new(),
        };
        assert_eq!(claim.overall(), "BROKEN");
    }

    #[test]
    fn overall_not_shipped_mixed() {
        let mut dims = BTreeMap::new();
        for d in DIMS {
            dims.insert(d.to_string(), if d == &DIMS[0] {
                DimState::Asserted
            } else {
                DimState::Unknown
            });
        }
        let claim = Claim {
            id: "c3".to_string(),
            subject: "subj".into(),
            text: "txt".to_string(),
            dims,
            last_verification: BTreeMap::new(),
        };
        assert_eq!(claim.overall(), "NOT SHIPPED");
    }

    #[test]
    fn overall_boundary_one_verified_rest_unknown() {
        let mut dims = BTreeMap::new();
        for d in DIMS {
            dims.insert(d.to_string(), DimState::Unknown);
        }
        if let Some(first) = DIMS.first() {
            dims.insert(first.to_string(), DimState::Verified);
        }
        let claim = Claim {
            id: "c4".to_string(),
            subject: "subj".into(),
            text: "txt".to_string(),
            dims,
            last_verification: BTreeMap::new(),
        };
        assert_eq!(claim.overall(), "NOT SHIPPED");
    }

    #[test]
    fn overall_boundary_one_failed_rest_unknown() {
        let mut dims = BTreeMap::new();
        for d in DIMS {
            dims.insert(d.to_string(), DimState::Unknown);
        }
        if let Some(first) = DIMS.first() {
            dims.insert(first.to_string(), DimState::Failed);
        }
        let claim = Claim {
            id: "c5".to_string(),
            subject: "subj".into(),
            text: "txt".to_string(),
            dims,
            last_verification: BTreeMap::new(),
        };
        assert_eq!(claim.overall(), "BROKEN");
    }

    #[test]
    #[should_panic]
    fn overall_adversarial_missing_dimension_panics() {
        // P
