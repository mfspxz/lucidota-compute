# Burn execution exec-cf3db259076e

- ts: 2026-10-09T20:11:55Z
- lane: nvidia
- task_id: task-52862977bf63
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for ok in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: ca7aac8836aff2bf
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=no, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 16367
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-cf3db259076e"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-cf3db259076e.txt

## Output excerpt

#[cfg(test)]
mod tests_ok {
    use super::Report;

    #[test]
    fn ok_true_when_no_failures() {
        let rep = Report {
            failures: Vec::new(),
            checked: 0,
        };
        assert!(rep.ok());
    }

    #[test]
    fn ok_false_when_one_failure() {
        let mut rep = Report {
            failures: Vec::new(),
            checked: 0,
        };
        rep.failures.push("error".to_string());
        assert!(!rep.ok());
    }

    #[test]
    fn ok_false_when_many_failures() {
        let mut rep = Report {
            failures: Vec::new(),
            checked: 0,
        };
        for i in 0..10_000 {
            rep.failures.push(format!("error {}", i));
        }
        assert!(!rep.ok());
    }

    #[test]
    fn ok_false_after_call_to_fail() {
        let mut rep = Report {
            failures: Vec::new(),
            checked: 0,
        };
        rep.fail("failure".to_string());
        assert!(!rep.ok());
    }

    #[test]
    fn ok_true_ignores_checked_field() {
        let rep = Report {
            failures: Vec::new(),
            checked: usize::MAX,
        };
        assert!(rep.ok());
    }

    #[test]
    fn adversarial_extremely_long_failure_messages() {
        let mut rep = Report {
            failures: Vec::new(),
            checked: 0,
        };
        let huge = vec![0u8; 2_000_000];
        let msg = String::from_utf8(huge).expect("UTF‑8");
        rep.failures.push(msg);
        assert!(!rep.ok());
    }
}
