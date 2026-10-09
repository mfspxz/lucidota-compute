# Burn execution exec-e21c740adfea

- ts: 2026-10-08T20:56:29Z
- lane: nvidia
- task_id: task-9901aa74760b
- kind: testgen_rs (round 11)
- objective: generate 6 unit tests for overall in model.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 2f6504f1eb18e75c
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 62858
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-e21c740adfea"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-e21c740adfea.txt

## Output excerpt

#[cfg(test)]
mod tests_overall {
    use super::{Claim, DimState, DIMS};

    fn make_claim(dims: impl IntoIterator<Item = (&'static str, DimState)>) -> Claim {
        let mut claim = Claim {
            id: "test".into(),
            subject: "".into(),
            text: "".into(),
            dims: DIMS.iter().map(|&d| (d.to_string(), DimState::Unknown)).collect(),
            last_verification: Default::default(),
        };
        for (d, s) in dims {
            if let Some(state) = claim.dims.get_mut(d) {
                *state = s;
            }
        }
        claim
    }

    #[test]
    fn all_verified_returns_shipped() {
        let claim = make_claim(DIMS.iter().map(|&d| (d, DimState::Verified)));
        assert_eq!(claim.overall(), "SHIPPED");
    }

    #[test]
    fn any_failed_returns_broken() {
        let mut dims = DIMS.iter().map(|&d| (d, DimState::Verified)).collect::<Vec<_>>();
        if let Some((first, _)) = dims.first_mut() {
            *first.1 = DimState::Failed;
        }
        let claim = make_claim(dims);
        assert_eq!(claim.overall(), "BROKEN");
    }

    #[test]
    fn mixed_unknown_and_asserted_returns_not_shipped() {
        let mut dims = DIMS.iter().map(|&d| (d, DimState::Unknown)).collect::<Vec<_>>();
        if let Some((first, _)) = dims.first_mut() {
            *first.1 = DimState::Asserted;
        }
        let claim = make_claim(dims);
        assert_eq!(claim.overall(), "NOT SHIPPED");
    }

    #[test]
    fn all_unknown_returns_not_shipped() {
        let claim = make_claim(DIMS.iter().map(|&d| (d, DimState::Unknown)));
        assert_eq!(claim.overall(), "NOT SHIPPED");
    }

    #[test]
    fn all_asserted_returns_not_shipped() {
        let claim = make_claim(DIMS.iter().map(|&d| (d, DimState::Asserted)));
        assert_eq!(claim.overall(), "NOT SHIPPED");
    }

    #[test]
    fn adversarial_out_of_bounds_dimension_is_ignored() {
        let mut claim = make_claim([]);
        claim.dims.insert("bogus".to_string(), DimState::Verified);
        assert_eq!(claim.overall(), "NOT SHIPPED");
    }
}
