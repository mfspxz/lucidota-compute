# Burn execution exec-2e4c046f5071

- ts: 2026-10-08T20:49:11Z
- lane: nvidia
- task_id: task-64cecc748d71
- kind: testgen_rs (round 9)
- objective: generate 6 unit tests for overall in model.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: a53f3889264db7b8
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15248
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-2e4c046f5071"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-2e4c046f5071.txt

## Output excerpt

#[cfg(test)]
mod tests_overall {
    use super::*;
    use std::collections::BTreeMap;

    fn make_claim(dims: BTreeMap<String, DimState>) -> Claim {
        Claim {
            id: "test-id".to_string(),
            subject: "test-subject".into(),
            text: "test-text".to_string(),
            dims,
            last_verification: BTreeMap::new(),
        }
    }

    #[test]
    fn all_verified_shipped() {
        let mut dims = BTreeMap::new();
        for d in DIMS {
            dims.insert(d.to_string(), DimState::Verified);
        }
        let claim = make_claim(dims);
        assert_eq!(claim.overall(), "SHIPPED");
    }

    #[test]
    fn any_failed_broken() {
        let mut dims = BTreeMap::new();
        for d in DIMS {
            dims.insert(d.to_string(), DimState::Unknown);
        }
        // set one dimension to Failed
        if let Some(first) = DIMS.first() {
            dims.insert(first.to_string(), DimState::Failed);
        }
        let claim = make_claim(dims);
        assert_eq!(claim.overall(), "BROKEN");
    }

    #[test]
    fn none_verified_nor_failed_not_shipped() {
        let mut dims = BTreeMap::new();
        for d in DIMS {
            dims.insert(d.to_string(), DimState::Asserted);
        }
        let claim = make_claim(dims);
        assert_eq!(claim.overall(), "NOT SHIPPED");
    }

    #[test]
    fn mixed_asserted_unknown_not_shipped() {
        let mut dims = BTreeMap::new();
        for d in DIMS {
            dims.insert(d.to_string(), if d == DIMS[0] { DimState::Asserted } else { DimState::Unknown });
        }
        let claim = make_claim(dims);
        assert_eq!(claim.overall(), "NOT SHIPPED");
    }

    #[test]
    fn failed_overrides_verified() {
        let mut dims = BTreeMap::new();
        for d in DIMS {
            dims.insert(d.to_string(), DimState::Verified);
        }
        // make two dimensions Failed
        if DIMS.len() >= 2 {
            let mut iter = DIMS.iter();
            if let Some(first) = iter.next() {
                dims.insert(first.to_string(), DimState::Failed);
            }
            if let Some(second) = iter.next() {
                dims.insert(second.to_string(), DimState::Failed);
            }
        }
        let claim = make_claim(dims);
        assert_eq!(claim.overall(), "BROKEN");
    }

    #[test]
    fn hostile_extra_dimensions_ignored() {
        let mut dims = BTreeMap::new();
        for d in DIMS {
            dims.insert(d.to_string(), DimState::Verified);
        }
        // inject a bogus dimension not in DIMS
        dims.insert("hacker-dim".to_string(), DimState::Failed);
        let claim = make_claim(dims);
        // overall should still see all DIMS as Verified -> SHIPPED, because lookup uses self.dims[*d]
        // and the extra key does not affect the iteration over DIMS.
        assert_eq!(claim.overall(), "SHIPPED");
    }
}
