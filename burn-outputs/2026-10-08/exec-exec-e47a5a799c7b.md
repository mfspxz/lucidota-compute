# Burn execution exec-e47a5a799c7b

- ts: 2026-10-08T20:52:39Z
- lane: nvidia
- task_id: task-e5210d25f6c0
- kind: testgen_rs (round 10)
- objective: generate 6 unit tests for overall in model.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 10917e7357c4403e
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 29960
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-e47a5a799c7b"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-e47a5a799c7b.txt

## Output excerpt

#[cfg(test)]
mod tests_overall {
    use super::*;
    use std::collections::BTreeMap;

    #[test]
    fn test_overall_all_verified_returns_shipped() {
        let claim = Claim {
            id: "c1".into(),
            subject: "".into(),
            text: "".into(),
            dims: DIMS.iter().map(|&d| (d.to_string(), DimState::Verified)).collect(),
            last_verification: BTreeMap::new(),
        };
        assert_eq!(claim.overall(), "SHIPPED");
    }

    #[test]
    fn test_overall_any_failed_returns_broken() {
        let mut dims = BTreeMap::new();
        for &d in DIMS {
            dims.insert(d.to_string(), DimState::Unknown);
        }
        dims.insert("Permission".to_string(), DimState::Failed);
        let claim = Claim {
            id: "c2".into(),
            subject: "".into(),
            text: "".into(),
            dims,
            last_verification: BTreeMap::new(),
        };
        assert_eq!(claim.overall(), "BROKEN");
    }

    #[test]
    fn test_overall_mixed_asserted_unknown_returns_not_shipped() {
        let mut dims = BTreeMap::new();
        for &d in DIMS {
            dims.insert(d.to_string(), if d == "Availability" { DimState::Asserted } else { DimState::Unknown });
        }
        let claim = Claim {
            id: "c3".into(),
            subject: "".into(),
            text: "".into(),
            dims,
            last_verification: BTreeMap::new(),
        };
        assert_eq!(claim.overall(), "NOT SHIPPED");
    }

    #[test]
    #[should_panic]
    fn test_overall_missing_dimension_panics() {
        let mut dims = BTreeMap::new();
        for &d in DIMS {
            if d != "Permission" {
                dims.insert(d.to_string(), DimState::Unknown);
            }
        }
        let claim = Claim {
            id: "c4".into(),
            subject: "".into(),
            text: "".into(),
            dims,
            last_verification: BTreeMap::new(),
        };
        let _ = claim.overall();
    }

    #[test]
    fn test_overall_extra_dimension_ignored() {
        let mut dims = BTreeMap::new();
        for &d in DIMS {
            dims.insert(d.to_string(), DimState::Unknown);
        }
        dims.insert("ExtraDim".to_string(), DimState::Verified);
        let claim = Claim {
            id: "c5".into(),
            subject: "".into(),
            text: "".into(),
            dims,
            last_verification: BTreeMap::new(),
        };
        assert_eq!(claim.overall(), "NOT SHIPPED");
    }

    #[test]
    fn test_overall_adversarial_invalid_dimstate() {
        let mut claim = Claim {
            id: "c6".into(),
            subject: "".into(),
            text: "".into(),
            dims: DIMS.iter().map(|&d| (d.to_string(), DimState::Unknown)).collect(),
            last_verification: BTreeMap::new(),
        };
        use std::mem::transmute;
        if let Some(v) = claim.dims.get_mut("Permission") {
            *v = unsafe { transmute::<u8, DimState>(255
