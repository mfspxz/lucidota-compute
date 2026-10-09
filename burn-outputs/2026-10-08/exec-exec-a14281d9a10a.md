# Burn execution exec-a14281d9a10a

- ts: 2026-10-08T20:57:48Z
- lane: nvidia
- task_id: task-3455ad7d14e4
- kind: testgen_rs (round 12)
- objective: generate 6 unit tests for ok in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: b00c15a2818b43cc
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 17325
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-a14281d9a10a"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-a14281d9a10a.txt

## Output excerpt

#[cfg(test)]
mod tests_ok {
    use super::Report;

    #[test]
    fn ok_when_no_failures() {
        let rep = Report { failures: Vec::new(), checked: 0 };
        assert!(rep.ok());
    }

    #[test]
    fn ok_when_single_failure() {
        let mut rep = Report { failures: Vec::new(), checked: 0 };
        rep.failures.push("error".to_string());
        assert!(!rep.ok());
    }

    #[test]
    fn ok_when_many_failures() {
        let mut rep = Report { failures: Vec::new(), checked: 0 };
        rep.failures.extend((0..10_000).map(|i| format!("err {}", i)));
        assert!(!rep.ok());
    }

    #[test]
    fn not_ok_when_failures_present() {
        let mut rep = Report { failures: Vec::new(), checked: 0 };
        rep.failures.push("fail".to_string());
        assert_eq!(rep.ok(), false);
    }

    #[test]
    fn not_ok_when_multiple_failures() {
        let mut rep = Report { failures: Vec::new(), checked: 0 };
        rep.failures.push("a".to_string());
        rep.failures.push("b".to_string());
        assert!(!rep.ok());
    }

    #[test]
    fn ok_adversarial_hostile_input() {
        let mut rep = Report { failures: Vec::new(), checked: 0 };
        // Extremely long Unicode string
        rep.failures.push("🚀".repeat(50_000));
        // Empty string
        rep.failures.push(String::new());
        // String with many spaces
        rep.failures.push(" ".repeat(1_000_000));
        assert!(!rep.ok());
    }
}
