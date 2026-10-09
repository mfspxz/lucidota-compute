# Burn execution exec-bca6985c1fcd

- ts: 2026-10-08T20:20:20Z
- lane: nvidia
- task_id: task-685df525fef7
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for overall in model.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: c70b171bd7fb1c64
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 28113
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-bca6985c1fcd"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-bca6985c1fcd.txt

## Output excerpt

#[cfg(test)]
mod tests_overall {
    use super::*;
    use std::collections::BTreeMap;

    fn base_claim() -> Claim {
        Claim {
            id: "test".into(),
            subject: "".into(),
            text: "".into(),
            dims: BTreeMap::new(),
            last_verification: BTreeMap::new(),
        }
    }

    #[test]
    fn all_verified_returns_shipped() {
        let mut claim = base_claim();
        for &d in DIMS {
            claim.dims.insert(d.to_string(), DimState::Verified);
        }
        assert_eq!(claim.overall(), "SHIPPED");
    }

    #[test]
    fn none_verified_no_failed_returns_not_shipped() {
        let mut claim = base_claim();
        for &d in DIMS {
            claim.dims.insert(d.to_string(), DimState::Unknown);
        }
        assert_eq!(claim.overall(), "NOT SHIPPED");
    }

    #[test]
    fn mix_asserted_and_verified_returns_not_shipped() {
        let mut claim = base_claim();
        for &d in DIMS {
            claim.dims.insert(
                d.to_string(),
                if d == DIMS[0] {
                    DimState::Asserted
                } else {
                    DimState::Verified
                },
            );
        }
        assert_eq!(claim.overall(), "NOT SHIPPED");
    }


