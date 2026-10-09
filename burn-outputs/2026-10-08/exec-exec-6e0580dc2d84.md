# Burn execution exec-6e0580dc2d84

- ts: 2026-10-08T20:42:42Z
- lane: nvidia
- task_id: task-9a1e7856da1b
- kind: testgen_rs (round 7)
- objective: generate 6 unit tests for overall in model.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 2c5694ea60a0f249
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14831
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-6e0580dc2d84"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-6e0580dc2d84.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_overall {
    use super::*;
    use std::collections::BTreeMap;

    fn make_claim(dims: BTreeMap<String, DimState>) -> Claim {
        Claim {
            id: "claim-id".into(),
            subject: "".into(),
            text: "".into(),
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
    fn any_failed_returns_broken() {
        let mut dims = BTreeMap::new();
        for d in DIMS {
            dims.insert(d.to_string(), DimState::Unknown);
        }
        // inject a single failed dimension
        if let Some(first) = DIMS.first() {
            dims.insert(first.to_string(), DimState::Failed);
        }
        let claim = make_claim(dims);
        assert_eq!(claim.overall(), "BROKEN");
    }

    #[test]
    fn mixed_unknown_asserted_returns_not_shipped() {
        let mut dims = BTreeMap::new();
        for d in DIMS {
            // alternate Unknown and Asserted to ensure neither all Verified nor any Failed
            let state = if dims.len() % 2 == 0 {
                DimState::Unknown
            } else {
                DimState::Asserted
            };
            dims.insert(d.to_string(), state);
        }
        let claim = make_claim(dims);
        assert_eq!(claim.overall(), "NOT SHIPPED");
    }

    #[test]
    fn multiple_failed_still_broken() {
        let mut dims = BTreeMap::new();
        for d in DIMS {
            dims.insert(d.to_string(), DimState::Unknown);
        }
        // fail two dimensions
        for d in DIMS.iter().take(2) {
            dims.insert(d.to_string(), DimState::Failed);
        }
        let claim = make_claim(dims);
        assert_eq!(claim.overall(), "BROKEN");
    }

    #[test]
    #[should_panic]
    fn adversarial_missing_dimension_panics() {
        // Build a Claim missing one dimension from DIMS
        let mut dims = BTreeMap::new();
        for d in DIMS.iter().skip(1) { // skip first dimension
            dims.insert(d.to_string(), DimState::Unknown);
        }
        let claim = make_claim(dims);
        // overall will index self.dims[*d] for the missing key -> panic
        let _ = claim.overall();
    }
}
```
