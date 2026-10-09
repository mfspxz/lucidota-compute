# Burn execution exec-3bd2dc69f835

- ts: 2026-10-08T21:07:45Z
- lane: nvidia
- task_id: task-36fdcc3f05b2
- kind: testgen_rs (round 15)
- objective: generate 6 unit tests for ok in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: e86556395f6849f0
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21379
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-3bd2dc69f835"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-3bd2dc69f835.txt

## Output excerpt

#[cfg(test)]
mod tests_ok {
    use super::*;
    use serde_json::{Map, Value};

    #[test]
    fn ok_empty_report() {
        let rep = Report { failures: Vec::new(), checked: 0 };
        assert!(rep.ok());
    }

    #[test]
    fn ok_after_valid_integrity_and_semantics() {
        let mut rep = Report { failures: Vec::new(), checked: 0 };
        let entries: Vec<Map<String, Value>> = Vec::new();
        integrity(&entries, &mut rep);
        semantics(&entries, &mut rep);
        assert!(rep.ok());
    }

    #[test]
    fn ok_checked_large_no_failures() {
        let mut rep = Report { failures: Vec::new(), checked: usize::MAX };
        assert!(rep.ok());
    }

    #[test]
    fn ok_false_after_one_failure() {
        let mut rep = Report { failures: Vec::new(), checked: 0 };
        rep.fail("dummy failure".to_string());
        assert!(!rep.ok());
    }

    #[test]
    fn ok_false_after_multiple_failures() {
        let mut rep = Report { failures: Vec::new(), checked: 0 };
        rep.fail("first".to_string());
        rep.fail("second".to_string());
        assert!(!rep.ok());
    }

    #[test]
    fn ok_adversarial_hostile_caller() {
        let mut rep = Report { failures: Vec::new(), checked: 0 };
        rep.fail("🧨".repeat(50_000).to_string());
        assert!(!rep.ok());
        rep.failures.clear();
        assert!(rep.ok());
    }
}
