# Burn execution exec-441c7bb112de

- ts: 2026-10-08T20:12:30Z
- lane: nvidia
- task_id: task-afd4f2ade38c
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for overall in model.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: ad4794d768f6452a
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 17672
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-441c7bb112de"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-441c7bb112de.txt

## Output excerpt

#[cfg(test)]
mod tests_overall {
    use super::*;
    use std::collections::BTreeMap;

    fn make_claim(dims: BTreeMap<String, DimState>) -> Claim {
        Claim {
            id: "test-id".into(),
            subject: "test-subject".into(),
            text: "test-text".into(),
            dims,
            last_verification: BTreeMap::new(),
        }
    }

    #[test]
    fn all_verified_returns_shipped() {
        let mut dims = BTreeMap::new();
        for d in DIMS {
            dims.insert(d.to_string(), DimState::Verified);
        }
        let claim = make_claim(dims);
        assert_eq!(claim.overall(), "SHIPPED");
    }

    #[test]
    fn no_verified_and_no_failed_returns_not_shipped() {
        let mut dims = BTreeMap::new();
        for d in DIMS {
            dims.insert(d.to_string(), DimState::Unknown);
        }
        let claim = make_claim(dims);
        assert_eq!(claim.overall(), "NOT SHIPPED");
    }

    #[test]
    fn any_failed_returns_broken() {
        let mut dims = BTreeMap::new();
        for d in DIMS {
            dims.insert(d.to_string(), DimState::Unknown);
        }
        if let Some(first) = DIMS.first() {
            dims.insert(first.to_string(), DimState::Failed);
        }
        let claim = make_claim(dims);
        assert_eq!(claim.overall(), "BROKEN");
    }

    #[test]
    #[should_panic]
    fn missing_dimension_causes_panic() {
        let mut dims = BTreeMap::new();
        for d in DIMS.iter().skip(1) {
            dims.insert(d.to_string(), DimState::Unknown);
        }
        let claim = make_claim(dims);
        let _ = claim.overall();
    }

    #[test]
    fn adversarial_extra_dimensions_are_ignored() {
        let mut dims = BTreeMap::new();
        for d in DIMS {
            dims.insert(d.to_string(), DimState::Verified);
        }
        dims.insert("hostile-dimension".to_string(), DimState::Failed);
        let claim = make_claim(dims);
        assert_eq!(claim.overall(), "SHIPPED");
    }
}
