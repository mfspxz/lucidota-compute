# Burn execution exec-a3a4625b6a5d

- ts: 2026-10-08T20:51:09Z
- lane: nvidia
- task_id: task-34d113456c9b
- kind: testgen_rs (round 10)
- objective: generate 6 unit tests for warn in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: f360369b730dff77
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 11900
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-a3a4625b6a5d"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-a3a4625b6a5d.txt

## Output excerpt

#[cfg(test)]
mod tests_warn {
    use super::Report;

    fn new_report() -> Report {
        Report {
            warnings: Vec::new(),
            failures: Vec::new(),
            checked: 0,
        }
    }

    #[test]
    fn warn_adds_single_message() {
        let mut rep = new_report();
        rep.warn("first warning".to_string());
        assert_eq!(rep.warnings.len(), 1);
        assert_eq!(rep.warnings[0], "first warning");
    }

    #[test]
    fn warn_preserves_insertion_order() {
        let mut rep = new_report();
        rep.warn("a".to_string());
        rep.warn("b".to_string());
        rep.warn("c".to_string());
        assert_eq!(rep.warnings, vec!["a", "b", "c"]);
    }

    #[test]
    fn warn_accepts_empty_string() {
        let mut rep = new_report();
        rep.warn("".to_string());
        assert_eq!(rep.warnings, vec![""]);
    }

    #[test]
    fn warn_does_not_affect_ok_status() {
        let mut rep = new_report();
        rep.warn("some warning".to_string());
        assert!(rep.ok()); // ok depends only on failures being empty
    }

    #[test]
    fn warn_handles_many_messages() {
        let mut rep = new_report();
        for i in 0..10_000 {
            rep.warn(format!("msg {}", i));
        }
        assert_eq!(rep.warnings.len(), 10_000);
        assert_eq!(rep.warnings.last().unwrap(), &"msg 9999".to_string());
    }

    #[test]
    fn warn_resists_adversarial_input() {
        let mut rep = new_report();
        // Very long string with Unicode and null bytes
        let huge = std::iter::repeat('🌀')
            .take(5_000_000)
            .collect::<String>();
        rep.warn(huge.clone());
        assert_eq!(rep.warnings.len(), 1);
        assert_eq!(rep.warnings[0], huge);
        // Additionally, ensure no panic when inserting many warnings after
        for _ in 0..100 {
            rep.warn("\0".to_string());
        }
        assert_eq!(rep.warnings.len(), 101);
    }
}
