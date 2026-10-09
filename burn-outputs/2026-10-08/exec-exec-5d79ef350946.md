# Burn execution exec-5d79ef350946

- ts: 2026-10-08T20:40:20Z
- lane: nvidia
- task_id: task-1086537f6421
- kind: testgen_rs (round 6)
- objective: generate 6 unit tests for overall in model.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: f3817e2cb0a4ae6e
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 66670
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-5d79ef350946"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-5d79ef350946.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_overall {
    use super::*;
    use std::collections::BTreeMap;

    #[test]
    fn overall_shipped_when_all_verified() {
        let claim = Claim {
            id: "c1".into(),
            subject: "".into(),
            text: "".into(),
            dims: DIMS.iter()
                .map(|&d| (d.to_string(), DimState::Verified))
                .collect(),
            last_verification: BTreeMap::new(),
        };
        assert_eq!(claim.overall(), "SHIPPED");
    }

    #[test]
    fn overall_broken_when_any_failed() {
        let claim = Claim {
            id: "c2".into(),
            subject: "".into(),
            text: "".into(),
            dims: DIMS.iter()
                .enumerate()
                .map(|(i, &d)| {
                    let state = if i == 0 {
                        DimState::Failed
                    } else {
                        DimState::Unknown
                    };
                    (d.to_string(), state)
                })
                .collect(),
            last_verification: BTreeMap::new(),
        };
        assert_eq!(claim.overall(), "BROKEN");
    }

    #[test]
    fn overall_not_shipped_when_mixed_unknown_and_verified() {
        let claim = Claim {
            id: "c3".into(),
            subject: "".into(),
            text: "".into(),
            dims: DIMS.iter()
                .enumerate()
                .map(|(i, &d)| {
                    let state = if i % 2 == 0 {
                        DimState::Verified
                    } else {
                        DimState::Unknown
                    };
                    (d.to_string(), state)
                })
                .collect(),
            last_verification: BTreeMap::new(),
        };
        assert_eq!(claim.overall(), "NOT SHIPPED");
    }

    #[test]
    #[should_panic]
    fn overall_panics_if_dimension_missing() {
        let claim = Claim {
            id: "c4".into(),
            subject: "".into(),
            text: "".into(),
            dims: BTreeMap::new(),
            last_verification: BTreeMap::new(),
        };
        let _ = claim.overall(); // should panic on missing key
    }

    #[test]
    fn overall_ignores_extra_dimensions() {
        let claim = Claim {
            id: "c5".into(),
            subject: "".into(),
            text: "".into(),
            dims: DIMS.iter()
                .map(|&d| (d.to_string(), DimState::Verified))
                .chain(std::iter::once(("extra".to_string(), DimState::Failed)))
                .collect(),
            last_verification: BTreeMap::new(),
        };
        assert_eq!(claim.overall(), "SHIPPED");
    }
}
```
