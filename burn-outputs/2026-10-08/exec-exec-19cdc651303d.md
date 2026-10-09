# Burn execution exec-19cdc651303d

- ts: 2026-10-08T20:15:53Z
- lane: nvidia
- task_id: task-00b418aaa27a
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for overall in model.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 1af0ff6f58a42636
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 28149
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-19cdc651303d"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-19cdc651303d.txt

## Output excerpt

#[cfg(test)]
mod tests_overall {
    use crate::model::{Claim, DimState, DIMS};
    use std::collections::BTreeMap;

    #[test]
    fn test_overall_all_verified() {
        let mut dims = BTreeMap::new();
        for &d in DIMS {
            dims.insert(d.to_string(), DimState::Verified);
        }
        let claim = Claim {
            id: "c1".into(),
            subject: "".into(),
            text: "".into(),
            dims,
            last_verification: BTreeMap::new(),
        };
        assert_eq!(claim.overall(), "SHIPPED");
    }

    #[test]
    fn test_overall_all_asserted() {
        let mut dims = BTreeMap::new();
        for &d in DIMS {
            dims.insert(d.to_string(), DimState::Asserted);
        }
        let claim = Claim {
            id: "c2".into(),
            subject: "".into(),
            text: "".into(),
            dims,
            last_verification: BTreeMap::new(),
        };
        assert_eq!(claim.overall(), "NOT SHIPPED");
    }

    #[test]
    fn test_overall_all_unknown() {
        let mut dims = BTreeMap::new();
        for &d in DIMS {
            dims.insert(d.to_string(), DimState::Unknown);
        }
        let claim = Claim {
            id: "c3".into(),
            subject: "".into(),
            text: "".into(),
            dims,
            last_verification: BTreeMap::new(),
        };
        assert_eq!(claim.overall(), "NOT SHIPPED");
    }

    #[test]
    fn test_overall_any_failed_single() {
        let mut dims = BTreeMap::new();
        for &d in DIMS {
            dims.insert(d.to_string(), DimState::Unknown);
        }
        if let Some(first) = DIMS.first() {
            dims.insert(first.to_string(), DimState::Failed);
        }
        let claim = Claim {
            id: "c4".into(),
            subject: "".into(),
            text: "".into(),
            dims,
            last_verification: BTreeMap::new(),
        };
        assert_eq!(claim.overall(), "BROKEN");
    }

    #[test]

