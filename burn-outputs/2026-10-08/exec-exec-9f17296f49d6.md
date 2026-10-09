# Burn execution exec-9f17296f49d6

- ts: 2026-10-08T20:26:44Z
- lane: nvidia
- task_id: task-d7cb7ef5fd28
- kind: testgen_rs (round 2)
- objective: generate 6 unit tests for overall in model.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: a7043b625679ed95
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 25554
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-9f17296f49d6"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-9f17296f49d6.txt

## Output excerpt

#[cfg(test)]
mod tests_overall {
    use super::*;
    use std::collections::BTreeMap;

    #[test]
    fn overall_all_verified_shipped() {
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
    fn overall_any_failed_broken() {
        let mut claim = Claim {
            id: "c2".into(),
            subject: "".into(),
            text: "".into(),
            dims: DIMS.iter()
                .map(|&d| (d.to_string(), DimState::Unknown))
                .collect(),
            last_verification: BTreeMap::new(),
        };
        if let Some(first) = DIMS.first() {
            claim.dims.insert(first.to_string(), DimState::Failed);
        }
        assert_eq!(claim.overall(), "BROKEN");
    }

    #[test]
    fn overall_not_shipped_when_no_verified_no_failed() {
        let claim = Claim {
            id: "c3".into(),
            subject: "".into(),
            text
