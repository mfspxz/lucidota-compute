# Burn execution exec-39c49d0e0737

- ts: 2026-10-08T20:51:14Z
- lane: nvidia
- task_id: task-43a256a7ef82
- kind: testgen_rs (round 10)
- objective: generate 6 unit tests for fail in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: d8ec916ab9c4af7b
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18607
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-39c49d0e0737"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-39c49d0e0737.txt

## Output excerpt

#[cfg(test)]
mod tests_fail {
    use super::*;
    use std::thread;
    use std::sync::mpsc;

    #[test]
    fn test_fail_records_message() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        rep.fail("test failure".to_string());
        assert_eq!(rep.failures.len(), 1);
        assert_eq!(rep.failures[0], "test failure");
        assert!(!rep.ok());
    }

    #[test]
    fn test_warn_records_message() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        rep.warn("test warning".to_string());
        assert_eq!(rep.warnings.len(), 1);
        assert_eq!(rep.warnings[0], "test warning");
        assert!(rep.ok());
    }

    #[test]
    fn test_ok_true_when_no_failures() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        assert!(rep.ok());
        rep.warn("something".to_string());
        assert!(rep.ok());
    }

    #[test]
    fn test_fail_with_empty_string() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        rep.fail("".to_string());
        assert_eq!(rep.failures.len(), 1);
        assert_eq!(rep.failures[0], "");
        assert!(!rep.ok());
    }

    #[test]
    fn test_fail_long_string_does_not_panic() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        let big = "x".repeat(10_000_000);
        rep.fail(big.clone());
        assert_eq!(rep.failures.len(), 1);
        assert_eq!(rep.failures[0].len(), 10_000_000);
        assert!(!rep.ok());
    }

    #[test]
    fn test_concurrent_fail_race() {
        let mut rep = Report {
            failures: Vec::new(),
            warnings: Vec::new(),
            checked: 0,
        };
        let (tx, rx) = mpsc::channel();
        let mut handles = Vec::new();
        for _ in 0..10 {
            let tx = tx.clone();
            let rep_ptr = &mut rep as *mut Report;
            handles.push(thread::spawn(move || {
                unsafe { &mut *rep_ptr }.fail("race".to_string());
                tx.send(()).unwrap();
            }));
        }
        for _ in 0..10 {
            rx.recv().unwrap();
        }
        for h in handles {
            h.join().unwrap();
        }
        assert!(rep.failures.len() <= 10);
        if !rep.failures.is_empty() {
            assert!(!rep.ok());
        }
    }
}
