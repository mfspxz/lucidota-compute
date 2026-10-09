# Burn execution exec-1ba0541ed08e

- ts: 2026-10-08T20:41:35Z
- lane: nvidia
- task_id: task-6d29272c4482
- kind: testgen_rs (round 7)
- objective: generate 6 unit tests for fail in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: b89ca38cc6a3933f
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21010
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-1ba0541ed08e"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-1ba0541ed08e.txt

## Output excerpt

#[cfg(test)]
mod tests_fail {
    use crate::audit::Report;

    #[test]
    fn fail_adds_one_failure() {
        let mut rep = Report::default();
        rep.fail("test".to_string());
        assert_eq!(rep.failures.len(), 1);
        assert_eq!(rep.failures[0], "test");
    }

    #[test]
    fn ok_is_false_after_fail() {
        let mut rep = Report::default();
        assert!(rep.ok());
        rep.fail("x".to_string());
        assert!(!rep.ok());
    }

    #[test]
    fn warnings_unchanged_by_fail() {
        let mut rep = Report::default();
        rep.warn("w".to_string());
        rep.fail("f".to_string());
        assert_eq!(rep.warnings.len(), 1);
        assert_eq!(rep.warnings[0], "w");
    }

    #[test]
    fn fail_with_empty_string() {
        let mut rep = Report::default();
        rep.fail("".to_string());
        assert_eq!(rep.failures.len(), 1);
        assert_eq!(rep.failures[0], "");
    }

    #[test]
    fn fail_with_large_message() {
        let mut rep = Report::default();
        let big = "x".repeat(10_000);
        rep.fail(big.clone());
        assert_eq!(rep.failures.len(), 1);
        assert_eq!(rep.failures[0], big);
    }

    #[test]
    fn fail_adversarial_many_calls() {
        let mut rep = Report::default();
        for i in 0..1000 {
            rep.fail(format!("msg{}", i));
        }
        assert_eq!(rep.failures.len(), 1000);
        for (i, f) in rep.failures.iter().enumerate() {
            assert_eq!(f, &format!("msg{}", i));
        }
    }
}
