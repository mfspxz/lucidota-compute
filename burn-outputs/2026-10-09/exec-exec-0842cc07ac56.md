# Burn execution exec-0842cc07ac56

- ts: 2026-10-09T20:00:58Z
- lane: nvidia
- task_id: task-3690cb6ec395
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for ok in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: ced84309415b0562
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=no, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 22718
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-0842cc07ac56"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-0842cc07ac56.txt

## Output excerpt

#[cfg(test)]
mod tests_ok {
    use super::Report;

    #[test]
    fn ok_true_when_no_failures() {
        let rep = Report {
            checked: 0,
            failures: Vec::new(),
        };
        assert!(rep.ok());
    }

    #[test]
    fn ok_true_with_high_check_count_but_no_failures() {
        let rep = Report {
            checked: usize::MAX,
            failures: Vec::new(),
        };
        assert!(rep.ok());
    }

    #[test]
    fn ok_true_after_creating_via_default_if_available() {
        // If Report implements Default, this tests the zero‑state path.
        // If not, the test will fail to compile, indicating the assumption is wrong.
        let rep = Report::default();
        assert!(rep.ok());
    }

    #[test]
    fn ok_false_after_single_failure() {
        let mut rep = Report {
            checked: 0,
            failures: Vec::new(),
        };
        rep.fail("something went wrong".to_string());
        assert!(!rep.ok());
    }

    #[test]
    fn ok_false_after_many_failures() {
        let mut rep = Report {
            checked: 0,
            failures: Vec::new(),
        };
        for i in 0..100 {
            rep.fail(format!("failure {}", i));
        }
        assert!(!rep.ok());
    }

    #[test]
    fn ok_adversarial_unicode_and_length() {
        let mut rep = Report {
            checked: 0,
            failures: Vec::new(),
        };
        // Very long string with non‑ASCII and embedded null‑like bytes (as UTF‑8)
        let bad = "🚀".repeat(10_000) + "\0";
        rep.fail(bad);
        assert!(!rep.ok());
    }
}
