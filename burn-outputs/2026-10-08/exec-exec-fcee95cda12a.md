# Burn execution exec-fcee95cda12a

- ts: 2026-10-08T20:46:26Z
- lane: nvidia
- task_id: task-17d282407815
- kind: testgen_rs (round 8)
- objective: generate 6 unit tests for overall in model.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 3aa64b882e675ce1
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 44540
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-fcee95cda12a"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-fcee95cda12a.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_overall {
    use super::{Claim, DimState, DIMS};

    fn make_claim(dims: Vec<(&str, DimState)>) -> Claim {
        let mut c = Claim {
            id: "test".into(),
            subject: "".into(),
            text: "".into(),
            dims: DIMS.iter().map(|&d| (d.to_string(), DimState::Unknown)).collect(),
            last_verification: std::collections::BTreeMap::new(),
        };
        for (d, state) in dims {
            c.dims.insert(d.to_string(), state);
        }
        c
    }

    #[test]
    fn all_verified_returns_shipped() {
        let claim = make_claim(DIMS.iter().map(|&d| (d, DimState::Verified)).collect());
        assert_eq!(claim.overall(), "SHIPPED");
    }

    #[test]
    fn any_failed_returns_broken() {
        let mut dims = Vec::new();
        for &d in DIMS {
            dims.push((d, DimState::Unknown));
        }
        if let Some((first, _)) = DIMS.first() {
            dims.iter_mut().find(|(k, _)| k == first).unwrap().1 = DimState::Failed;
        }
        let claim = make_claim(dims);
        assert_eq!(claim.overall(), "BROKEN");
    }

    #[test]
    fn none_verified_no_failed_returns_not_shipped() {
        let claim = make_claim(DIMS.iter().map(|&d| (d, DimState::Unknown)).collect());
        assert_eq!(claim.overall(), "NOT SHIPPED");
    }

    #[test]
    fn partial_verified_returns_not_shipped() {
        let mut dims = Vec::new();
        for &d in DIMS {
            dims.push((d, DimState::Unknown));
        }
        for (i, (d, state)) in dims.iter_mut().enumerate() {
            if i % 2 == 0 {
                *state = DimState::Verified;
            }
        }
        let claim = make_claim(dims);
        assert_eq!(claim.overall(), "NOT SHIPPED");
    }

    #[test]
    fn partial_failed_returns_broken() {
        let mut dims = Vec::new();
        for &d in DIMS {
            dims.push((d, DimState::Verified));
        }
        if let Some((first, _)) = DIMS.first() {
            dims.iter_mut().find(|(k, _)| k == first).unwrap().1 = DimState::Failed;
        }
        let claim = make_claim(dims);
        assert_eq!(claim.overall(), "BROKEN");
    }

    #[test]
    fn adversarial_missing_dimension_panics() {
        let mut claim = Claim {
            id: "bad".into(),
            subject: "".into(),
            text: "".into(),
            dims: DIMS.iter()
                .skip(1)
                .map(|&d| (d.to_string(), DimState::Unknown))
                .collect(),
            last_verification: std::collections::BTreeMap::new(),
        };
        let result = std::panic::catch_unwind(|| claim.overall());
        assert!(result.is_err(), "overall should panic when a dimension is missing");
    }
}
```
