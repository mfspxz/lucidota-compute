# Burn execution exec-e0096cb5ccc3

- ts: 2026-10-08T20:11:29Z
- lane: nvidia
- task_id: task-f09209c58aa6
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for ok in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 99cbb6a82d45e324
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 26921
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-e0096cb5ccc3"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-e0096cb5ccc3.txt

## Output excerpt

#[cfg(test)]
mod tests_ok {
    use super::{Report, integrity};
    use serde_json::{Map, Value};

    #[test]
    fn test_ok_new_report_is_true() {
        let rep = Report::new();
        assert!(rep.ok());
    }

    #[test]
    fn test_ok_after_checks_no_failures_true() {
        let mut rep = Report::new();
        rep.checked += 1_000_000;
        assert!(rep.ok());
    }

    #[test]
    fn test_ok_boundary_large_checked_true() {
        let mut rep = Report::new();
        rep.checked = usize::MAX;
        assert!(rep.ok());
    }

    #[test]
    fn test_ok_one_failure_false() {
        let mut rep = Report::new();
        rep.fail("failure".to_string());
        assert!(!rep.ok());
    }

    #[test]
    fn test_ok_multiple_failures_false() {
        let mut rep = Report::new();
        rep.fail("first".to_string());
        rep.fail("second".to_string());
        rep.fail("third".to_string());
        assert!(!rep.ok());
    }

    #[test]
    fn test_ok_adversarial_malformed_entries_false() {
        let mut rep = Report::new();
        // Entry missing all required keys: kind, schema, prev_hash, hash, recorded_at
        let mut bad = Map::new();

