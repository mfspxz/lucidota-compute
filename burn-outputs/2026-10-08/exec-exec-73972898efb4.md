# Burn execution exec-73972898efb4

- ts: 2026-10-08T20:19:06Z
- lane: nvidia
- task_id: task-3a93624d1635
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for ok in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: ddb68f1572559674
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 24385
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-73972898efb4"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-73972898efb4.txt

## Output excerpt

#[cfg(test)]
mod tests_ok {
    use super::*;

    #[test]
    fn new_report_is_ok() {
        let rep = Report {
            checked: 0,
            failures: Vec::new(),
        };
        assert!(rep.ok());
    }

    #[test]
    fn after_checks_no_failures_is_ok() {
        let mut rep = Report {
            checked: 0,
            failures: Vec::new(),
        };
        rep.checked += 7;
        assert!(rep.ok());
    }

    #[test]
    fn boundary_max_checked_still_ok() {
        let mut rep = Report {
            checked: 0,
            failures: Vec::new(),
        };
        rep.checked = usize::MAX;
        assert!(rep.ok());
    }

    #[test]
    fn single_failure_makes_not_ok() {
        let mut rep = Report {
            checked: 0,
            failures: Vec::new(),
        };
        rep.fail("integrity error");
        assert!(!rep.ok());
    }

    #[test]
    fn multiple_failures_makes_not_ok() {
        let mut rep = Report {
            checked: 0,
            failures: Vec::new(),
        };
        rep.fail("first");
        rep.fail("second");
        rep.fail("third");
        assert!(!rep.ok());
    }

    #[test]
    fn adversarial_long_message_still_not_ok() {
        let mut rep = Report {
            checked: 0,
            failures: Vec::new(),
        };
        let msg = "x".repeat(10_000);
        rep.fail(&msg);
        assert!(!rep.ok());
    }
}
