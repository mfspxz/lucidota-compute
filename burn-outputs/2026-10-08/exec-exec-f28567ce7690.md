# Burn execution exec-f28567ce7690

- ts: 2026-10-08T20:25:21Z
- lane: nvidia
- task_id: task-6b79dbc72581
- kind: testgen_rs (round 2)
- objective: generate 6 unit tests for ok in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 92f53913ecda525b
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 12312
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-f28567ce7690"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-f28567ce7690.txt

## Output excerpt

#[cfg(test)]
mod tests_ok {
    use super::super::audit::Report;

    #[test]
    fn ok_true_when_no_failures() {
        let rep = Report::default();
        assert!(rep.ok());
    }

    #[test]
    fn ok_false_after_single_failure() {
        let mut rep = Report::default();
        rep.fail("something went wrong");
        assert!(!rep.ok());
    }

    #[test]
    fn ok_false_with_many_failures() {
        let mut rep = Report::default();
        for i in 0..10_000 {
            rep.fail(format!("failure {}", i));
        }
        assert!(!rep.ok());
    }

    #[test]
    fn ok_unaffected_by_checked_field() {
        let mut rep = Report::default();
        rep.checked = usize::MAX;
        assert!(rep.ok()); // no failures
        rep.fail("error");
        assert!(!rep.ok());
    }

    #[test]
    fn ok_adversarial_large_failure_messages() {
        let mut rep = Report::default();
        let huge = "x".repeat(1_000_000);
        rep.fail(&huge);
        assert!(!rep.ok());
        for _ in 0..10 {
            rep.fail(&huge);
        }
        assert!(!rep.ok());
    }

    #[test]
    fn ok_adversarial_hostile_caller() {
        // Simulate a hostile caller that retains a mutable reference and
        // tries to confuse the state by manually mutating the failures vector.
        let mut rep = Report::default();
        {
            let failures = &mut rep.failures;
            failures.push("benign".to_string());
            // Intentionally corrupt the vector length to zero while keeping capacity.
            failures.clear();
            // Now add a failure through the official API.
            rep.fail("real");
        }
        // The vector now contains exactly one failure, so ok must be false.
        assert!(!rep.ok());
    }
}
