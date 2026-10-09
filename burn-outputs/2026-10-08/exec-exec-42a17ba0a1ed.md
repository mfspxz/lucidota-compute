# Burn execution exec-42a17ba0a1ed

- ts: 2026-10-08T20:48:39Z
- lane: nvidia
- task_id: task-fbe23df631ad
- kind: testgen_rs (round 9)
- objective: generate 6 unit tests for ok in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 781dae2f6a087f8c
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 53656
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-42a17ba0a1ed"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-42a17ba0a1ed.txt

## Output excerpt

#[cfg(test)]
mod tests_ok {
    use super::*;

    #[test]
    fn ok_when_no_failures() {
        let rep = Report { failures: Vec::new(), checked: 0 };
        assert!(rep.ok());
    }

    #[test]
    fn ok_when_failures_present() {
        let mut rep = Report { failures: Vec::new(), checked: 0 };
        rep.failures.push("error".to_string());
        assert!(!rep.ok());
    }

    #[test]
    fn ok_boundary_many_failures() {
        let mut rep = Report { failures: Vec::new(), checked: 0 };
        for i in 0..10_000 {
            rep.failures.push(format!("failure {}", i));
        }
        assert!(!rep.ok());
    }

    #[test]
    fn ok_error_path_empty_failure() {
        let mut rep = Report { failures: Vec::new(), checked: 0 };
        rep.failures.push("".to_string());
        assert!(!rep.ok());
    }

    #[test]
    fn ok_error_path_after_clear() {
        let mut rep = Report { failures: Vec::new(), checked: 0 };
        rep.failures.push("fail".to_string());
        rep.failures.clear();
        assert!(rep.ok());
    }

    #[test]
    fn ok_adversarial_hostile_unicode() {
        let mut rep = Report { failures: Vec::new(), checked: 0 };
        let hostile = "🚀\u{0000}\u{1F600}\u{FFFD}\u{10FFFF}";
        rep.failures.push(hostile.to_string());
        assert!(!rep.ok());
    }
}
