# Burn execution exec-f8020759fb82

- ts: 2026-10-08T20:36:16Z
- lane: nvidia
- task_id: task-ad612978207d
- kind: testgen_rs (round 5)
- objective: generate 6 unit tests for overall in model.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: ac1b74cd96fa84bf
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 16885
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-f8020759fb82"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-f8020759fb82.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_overall {
    use super::{Claim, DimState, DIMS};

    #[test]
    fn test_overall_all_verified_returns_shipped() {
        let mut claim = Claim {
            id: "c1".into(),
            subject: "s".into(),
            text: "t".into(),
            dims: DIMS.iter().map(|d| (d.to_string(), DimState::Verified)).collect(),
            last_verification: Default::default(),
        };
        assert_eq!(claim.overall(), "SHIPPED");
    }

    #[test]
    fn test_overall_any_failed_returns_broken() {
        let mut claim = Claim {
            id: "c2".into(),
            subject: "s".into(),
            text: "t".into(),
            dims: DIMS.iter()
                .enumerate()
                .map(|(i, d)| {
                    let state = if i == 0 { DimState::Failed } else { DimState::Unknown };
                    (d.to_string(), state)
                })
                .collect(),
            last_verification: Default::default(),
        };
        assert_eq!(claim.overall(), "BROKEN");
    }

    #[test]
    fn test_overall_no_verified_no_failed_returns_not_shipped() {
        let claim = Claim {
            id: "c3".into(),
            subject: "s".into(),
            text: "t".into(),
            dims: DIMS.iter().map(|d| (d.to_string(), DimState::Unknown)).collect(),
            last_verification: Default::default(),
        };
        assert_eq!(claim.overall(), "NOT SHIPPED");
    }

    #[test]
    #[should_panic]
    fn test_overall_missing_dim_panics() {
        // Construct a Claim missing one dimension entry.
        let mut dims = std::collections::BTreeMap::new();
        for d in DIMS.iter().skip(1) {
            dims.insert(d.to_string(), DimState::Unknown);
        }
        let claim = Claim {
            id: "c4".into(),
            subject: "s".into(),
            text: "t".into(),
            dims,
            last_verification: Default::default(),
        };
        // Accessing the missing DIMS[0] will cause a panic in `overall`.
        let _ = claim.overall();
    }

    #[test]
    fn test_overall_extra_keys_ignored() {
        let mut claim = Claim {
            id: "c5".into(),
            subject: "s".into(),
            text: "t".into(),
            dims: DIMS.iter().map(|d| (d.to_string(), DimState::Unknown)).collect(),
            last_verification: Default::default(),
        };
        // Add an unrelated key/value pair.
        claim.dims.insert("spam".to_string(), DimState::Verified);
        assert_eq!(claim.overall(), "NOT SHIPPED");
    }

    #[test]
    fn test_overall_adversarial_hostile_mutation_after_check() {
        let mut claim = Claim {
            id: "c6".into(),
            subject: "s".into(),
            text: "t".into(),
            dims: DIMS.iter().map(|d| (d.to_string(), DimState::Verified)).collect(),
            last_verification: Default::default(),
        };
        // Hostile code reads the result, then mutates a dimension.
        let first = cl
