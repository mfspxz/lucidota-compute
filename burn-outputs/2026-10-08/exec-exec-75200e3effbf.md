# Burn execution exec-75200e3effbf

- ts: 2026-10-08T20:59:16Z
- lane: nvidia
- task_id: task-684bb3c46c40
- kind: testgen_rs (round 12)
- objective: generate 6 unit tests for overall in model.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: c72c895ff473b368
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 34499
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-75200e3effbf"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-75200e3effbf.txt

## Output excerpt

#[cfg(test)]
mod tests_overall {
    use super::{Claim, DimState, DIMS};
    use std::collections::BTreeMap;

    fn claim_with_dims(pairs: Vec<(&str, DimState)>) -> Claim {
        Claim {
            id: "c".into(),
            subject: "".into(),
            text: "".into(),
            dims: pairs.into_iter()
                .map(|(k, v)| (k.to_string(), v))
                .collect(),
            last_verification: BTreeMap::new(),
        }
    }

    #[test]
    fn all_verified_returns_shipped() {
        let dims: Vec<(&str, DimState)> = DIMS.iter().map(|&d| (d, DimState::Verified)).collect();
        let c = claim_with_dims(dims);
        assert_eq!(c.overall(), "SHIPPED");
    }

    #[test]
    fn any_failed_returns_broken() {
        let mut dims: Vec<(&str, DimState)> = DIMS.iter()
            .map(|&d| (d, DimState::Verified))
            .collect();
        if let Some((first, _)) = dims.get_mut(0) {
            *first = (*first, DimState::Failed);
        }
        let c = claim_with_dims(dims);
        assert_eq!(c.overall(), "BROKEN");
    }

    #[test]
    fn none_verified_nor_failed_returns_not_shipped() {
        let dims: Vec<(&str, DimState)> = DIMS.iter()
            .map(|&d| (d, DimState::Unknown))
            .collect();
        let c = claim_with_dims(dims);
        assert_eq!(c.overall(), "NOT SHIPPED");
    }

    #[test]
    fn some_asserted_others_unknown_returns_not_shipped() {
        let mut dims: Vec<(&str, DimState)> = DIMS.iter()
            .map(|&d| (d, DimState::Unknown))
            .collect();
        if let Some((first, _)) = dims.get_mut(0) {
            *first = (*first, DimState::Asserted);
        }
        let c = claim_with_dims(dims);
        assert_eq!(c.overall(), "NOT SHIPPED");
    }

    #[test]
    fn failed_overrides_verified_returns_broken() {
        let mut dims: Vec<(&str, DimState)> = DIMS.iter()
            .map(|&d| (d, DimState::Verified))
            .collect();
        if let Some((last, _)) = dims.last_mut() {
            *last = (last.0, DimState::Failed);
        }
        let c = claim_with_dims(dims);
        assert_eq!(c.overall(), "BROKEN");
    }

    #[test]
    #[should_panic]
    fn missing_dim_key_panics() {
        // Provide dims missing one DIMS entry
        let mut dims = BTreeMap::new();
        for &d in DIMS.iter().skip(1) {
            dims.insert(d.to_string(), DimState::Verified);
        }
        let c = Claim {
            id: "c".into(),
            subject: "".into(),
            text: "".into(),
            dims,
            last_verification: BTreeMap::new(),
        };
        let _ = c.overall(); // should panic on missing key
    }

    #[test]
    fn extra_keys_are_ignored() {
        let mut dims = BTreeMap::new();
        for &d in DIMS {
            dims.insert(d.to_string(), DimState::Verified);
        }
        dims.insert("extra".to_string(), DimState::Failed); // should not affect overall
        let c = Claim {
            id: "c".into(
