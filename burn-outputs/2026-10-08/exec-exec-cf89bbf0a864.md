# Burn execution exec-cf89bbf0a864

- ts: 2026-10-08T20:22:21Z
- lane: nvidia
- task_id: task-9a2c05934d06
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for ok in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 5b6a874983cc4674
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 26050
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-cf89bbf0a864"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-cf89bbf0a864.txt

## Output excerpt

#[cfg(test)]
mod tests_ok {
    use super::*; // brings Report, Map, Value into scope

    #[test]
    fn ok_when_no_failures() {
        let rep = Report::new();
        assert!(rep.ok());
    }

    #[test]
    fn ok_false_after_one_failure() {
        let mut rep = Report::new();
        rep.fail("some error");
        assert!(!rep.ok());
    }

    #[test]
    fn ok_false_after_many_failures() {
        let mut rep = Report::new();
        for i in 0..1000 {
            rep.fail(format!("error {}", i));
        }
        assert!(!rep.ok());
    }

    #[test]
    fn ok_true_on_fresh_report_after_failures() {
        let mut rep = Report::new();
        rep.fail("error");
        let rep2 = Report::new();
        assert!(rep2.ok());
    }

    #[test]
    fn ok_unaffected_by_checked_field() {
        let mut rep = Report::new();
        // Increment checked via integrity with empty input
        let entries: &[crate::Map<String, crate::Value>] = &[];
        crate::integrity(entries, &mut rep);
        assert!(rep.ok());
    }

    #[test]
    fn ok_adversarial_malfailure_strings() {
        let mut rep = Report::new();
        rep.fail("error \u{0} \u{FFFD} 🚀");
        assert!(!rep.ok());
    }
}
