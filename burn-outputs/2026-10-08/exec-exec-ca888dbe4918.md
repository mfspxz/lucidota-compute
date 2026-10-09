# Burn execution exec-ca888dbe4918

- ts: 2026-10-08T20:46:34Z
- lane: nvidia
- task_id: task-9ba672770f17
- kind: testgen_rs (round 8)
- objective: generate 6 unit tests for lower in model.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: a2e5275cbd4c40ec
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 54715
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-ca888dbe4918"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-ca888dbe4918.txt

## Output excerpt

#[cfg(test)]
mod tests_lower {
    use super::DimState;

    #[test]
    fn test_lower_unknown() {
        assert_eq!(DimState::Unknown.lower(), "unknown");
    }

    #[test]
    fn test_lower_asserted() {
        assert_eq!(DimState::Asserted.lower(), "asserted");
    }

    #[test]
    fn test_lower_verified() {
        assert_eq!(DimState::Verified.lower(), "verified");
    }

    #[test]
    fn test_lower_failed_not_unknown() {
        assert_ne!(DimState::Failed.lower(), "unknown");
    }

    #[test]
    fn test_lower_failed_not_asserted() {
        assert_ne!(DimState::Failed.lower(), "asserted");
    }

    #[test]
    fn test_lower_adversarial_concurrent() {
        use std::thread;
        let v = DimState::Failed;
        let handle = thread::spawn(move || v.lower());
        assert_eq!(handle.join().unwrap(), "failed");
    }
}
