# Burn execution exec-b7ffad219874

- ts: 2026-10-08T20:30:55Z
- lane: nvidia
- task_id: task-5067de9e170a
- kind: testgen_rs (round 3)
- objective: generate 6 unit tests for overall in model.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 75b8bd0f3b40b536
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 83438
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-b7ffad219874"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-b7ffad219874.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_overall {
    use super::{Claim, DimState, DIMS};

    fn make_claim(dims: Vec<(&'static str, DimState)>) -> Claim {
        let mut claim = Claim {
            id: "test".into(),
            subject: "".into(),
            text: "".into(),
            dims: DIMS.iter().map(|&d| (d.to_string(), DimState::Unknown)).collect(),
            last_verification: Default::default(),
        };
        for (d, s) in dims {
            claim.dims.insert(d.to_string(), s);
        }
        claim
    }

    #[test]
    fn overall_all_verified_shipped() {
        let dims = DIMS.iter().map(|&d| (d, DimState::Verified)).collect();
        let claim = make_claim(dims);
        assert_eq!(claim.overall(), "SHIPPED");
    }

    #[test]
    fn overall_any_failed_broken() {
        let mut dims = DIMS.iter().map(|&d| (d, DimState::Unknown)).collect::<Vec<_>>();
        if let Some(first) = dims.get_mut(0) {
            first.1 = DimState::Failed;
        }
        let claim = make_claim(dims);
        assert_eq!(claim.overall(), "BROKEN");
    }

    #[test]
    fn overall_not_shipped_when_mixed() {
        let mut dims = DIMS.iter().map(|&d| (d, DimState::Unknown)).collect::<Vec<_>>();
        if let Some(first) = dims.get_mut(0) {
            first.1 = DimState::Asserted;
        }
        if let Some(second) = dims.get_mut(1) {
            second.1 = DimState::Verified;
        }
        let claim = make_claim(dims);
        assert_eq!(claim.overall(), "NOT SHIPPED");
    }

    #[test]
    fn overall_boundary_all_unknown() {
        let dims = DIMS.iter().map(|&d| (d, DimState::Unknown)).collect();
        let claim = make_claim(dims);
        assert_eq!(claim.overall(), "NOT SHIPPED");
    }

    #[test]
    fn overall_boundary_one_verified_rest_unknown() {
        let mut dims = DIMS.iter().map(|&d| (d, DimState::Unknown)).collect::<Vec<_>>();
        if let Some(first) = dims.get_mut(0) {
            first.1 = DimState::Verified;
        }
        let claim = make_claim(dims);
        assert_eq!(claim.overall(), "NOT SHIPPED");
    }

    #[test]
    fn adversarial_extra_dims_ignored() {
        let mut claim = Claim {
            id: "adv".into(),
            subject: "".into(),
            text: "".into(),
            dims: DIMS.iter().map(|&d| (d.to_string(), DimState::Unknown)).collect(),
            last_verification: Default::default(),
        };
        claim.dims.insert("evil_dim".to_string(), DimState::Verified);
        if let Some(first_dim) = DIMS.first() {
            claim.dims.insert(first_dim.to_string(), DimState::Failed);
        }
        assert_eq!(claim.overall(), "BROKEN");
    }
}
```
