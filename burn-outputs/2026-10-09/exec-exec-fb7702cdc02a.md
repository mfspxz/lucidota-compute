# Burn execution exec-fb7702cdc02a

- ts: 2026-10-09T20:00:57Z
- lane: nvidia
- task_id: task-1b17dd2139bf
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for fail in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 6cd591c7dee876be
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=no, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 24658
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-fb7702cdc02a"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-fb7702cdc02a.txt

## Output excerpt

#[cfg(test)]
mod tests_fail {
    use super::Report;

    #[test]
    fn fail_zero_is_ok() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        assert!(rep.ok());
    }

    #[test]
    fn fail_one_makes_not_ok() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        rep.fail("oops".to_string());
        assert!(!rep.ok());
        assert_eq!(rep.failures.len(), 1);
        assert_eq!(rep.failures[0], "oops");
    }

    #[test]
    fn fail_many_accumulates() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        for i in 0..100 {
            rep.fail(format!("msg {}", i));
        }
        assert!(!rep.ok());
        assert_eq!(rep.failures.len(), 100);
        for (i, f) in rep.failures.iter().enumerate() {
            assert_eq!(f, &format!("msg {}", i));
        }
    }

    #[test]
    fn warnings_do_not_affect_ok() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        rep.warn("warning".to_string());
        assert!(rep.ok());
        rep.fail("error".to_string());
        assert!(!rep.ok());
        assert_eq!(rep.warnings.len(), 1);
        assert_eq!(rep.failures.len(), 1);
    }

    #[test]
    fn fail_empty_string_is_recorded() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        rep.fail("".to_string());
        assert!(!rep.ok());
        assert_eq!(rep.failures[0], "");
    }

    #[test]
    fn adversarial_hostile_caller() {
        let mut s = String::from("hostile");
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        rep.fail(s);
        // `s` has been moved; we can reassign it without affecting the stored failure.
        s = String::from("tampered");
        assert_eq!(rep.failures[0], "hostile");
    }
}
