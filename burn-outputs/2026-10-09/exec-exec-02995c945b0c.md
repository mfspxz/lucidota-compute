# Burn execution exec-02995c945b0c

- ts: 2026-10-09T04:43:31Z
- lane: nvidia
- task_id: task-e8533075c572
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for ok in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 2e1693c59eca1e6d
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=no, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21244
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-02995c945b0c"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-02995c945b0c.txt

## Output excerpt

#[cfg(test)]
mod tests_ok {
    use crate::Report;

    #[test]
    fn ok_true_when_failures_empty() {
        let rep = Report { checked: 0, failures: Vec::new() };
        assert!(rep.ok());
    }

    #[test]
    fn ok_false_when_one_failure() {
        let mut rep = Report { checked: 0, failures: Vec::new() };
        rep.failures.push("error".to_string());
        assert!(!rep.ok());
    }

    #[test]
    fn ok_false_when_many_failures() {
        let mut rep = Report { checked: 0, failures: Vec::new() };
        for i in 0..10_000 {
            rep.failures.push(format!("err {}", i));
        }
        assert!(!rep.ok());
    }

    #[test]
    fn ok_false_then_true_after_pop() {
        let mut rep = Report { checked: 0, failures: Vec::new() };
        rep.failures.push("error".to_string());
        assert!(!rep.ok());
        rep.failures.pop();
        assert!(rep.ok());
    }

    #[test]
    fn ok_false_regardless_of_checked() {
        let rep = Report { checked: 999_999, failures: vec!["bad".to_string()] };
        assert!(!rep.ok());
    }

    #[test]
    fn ok_adversarial_unicode_and_large_checked() {
        let mut rep = Report { checked: usize::MAX, failures: Vec::new() };
        rep.failures.push("🚀".to_string());
        rep.failures.push("✅".to_string());
        assert!(!rep.ok());
    }
}
