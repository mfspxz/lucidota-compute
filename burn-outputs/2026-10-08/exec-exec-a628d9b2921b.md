# Burn execution exec-a628d9b2921b

- ts: 2026-10-08T20:32:59Z
- lane: nvidia
- task_id: task-d445c2d1c886
- kind: testgen_rs (round 4)
- objective: generate 6 unit tests for ok in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: efb78393ac684176
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 83947
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-a628d9b2921b"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-a628d9b2921b.txt

## Output excerpt

#[cfg(test)]
mod tests_ok {
    use super::Report;

    #[test]
    fn ok_empty_report() {
        let rep = Report { checked: 0, failures: Vec::new() };
        assert!(rep.ok());
    }

    #[test]
    fn ok_after_one_failure() {
        let mut rep = Report { checked: 0, failures: Vec::new() };
        rep.fail("error");
        assert!(!rep.ok());
    }

    #[test]
    fn ok_after_many_failures() {
        let mut rep = Report { checked: 0, failures: Vec::new() };
        for i in 0..50 {
            rep.fail(format!("error {}", i));
        }
        assert!(!rep.ok());
    }

    #[test]
    fn ok_false_with_empty_string_failure() {
        let mut rep = Report { checked: 0, failures: Vec::new() };
        rep.fail(""); // empty string still counts as a failure
        assert!(!rep.ok());
    }

    #[test]
    fn ok_true_ignores_checked() {
        let mut rep = Report { checked: usize::MAX, failures: Vec::new() };
        assert!(rep.ok());
        rep.fail("something");
        assert!(!rep.ok());
    }

    #[test]
    fn ok_adversarial_large_capacity_and_huge_message() {
        let mut rep = Report {
            checked: 0,
            failures: Vec::with_capacity(usize::MAX / 2), // huge capacity, zero length
        };
        assert!(rep.ok(), "should be ok with zero length despite huge capacity");
        let huge = vec!['x'; 1_000_000].into_iter().collect::<String>();
        rep.fail(&huge);
        assert!(!rep.ok(), "should fail after adding a failure");
        for _ in 0..10 {
            rep.fail(&huge);
        }
        assert!(!rep.ok());
    }
}
