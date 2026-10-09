# Burn execution exec-fa675d7d30a6

- ts: 2026-10-08T20:31:53Z
- lane: nvidia
- task_id: task-b8d57ff8fc4f
- kind: testgen_rs (round 4)
- objective: generate 6 unit tests for warn in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: beed79ff86419e57
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19671
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-fa675d7d30a6"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-fa675d7d30a6.txt

## Output excerpt

#[cfg(test)]
mod tests_warn {
    use super::Report;

    #[test]
    fn warn_adds_single_message() {
        let mut rep = Report {
            warnings: Vec::new(),
            failures: Vec::new(),
            checked: 0,
        };
        rep.warn("hello".to_string());
        assert_eq!(rep.warnings.len(), 1);
        assert_eq!(rep.warnings[0], "hello");
    }

    #[test]
    fn warn_accumulates_multiple_messages() {
        let mut rep = Report {
            warnings: Vec::new(),
            failures: Vec::new(),
            checked: 0,
        };
        rep.warn("a".to_string());
        rep.warn("b".to_string());
        rep.warn("c".to_string());
        assert_eq!(rep.warnings, vec!["a", "b", "c"]);
    }

    #[test]
    fn warn_handles_empty_string() {
        let mut rep = Report {
            warnings: Vec::new(),
            failures: Vec::new(),
            checked: 0,
        };
        rep.warn("".to_string());
        assert_eq!(rep.warnings, vec![""]);
    }

    #[test]
    fn warn_preserves_unicode() {
        let mut rep = Report {
            warnings: Vec::new(),
            failures: Vec::new(),
            checked: 0,
        };
        rep.warn("🦀🚀".to_string());
        assert_eq!(rep.warnings, vec!["🦀🚀"]);
    }

    #[test]
    fn warn_does_not_influence_ok() {
        let mut rep = Report {
            warnings: Vec::new(),
            failures: Vec::new(),
            checked: 0,
        };
        assert!(rep.ok());
        rep.warn("note".to_string());
        assert!(rep.ok()); // warnings ignored by ok()
        rep.failures.push("oops".to_string());
        assert!(!rep.ok());
    }

    #[test]
    fn warn_resists_adversarial_input() {
        let mut rep = Report {
            warnings: Vec::new(),
            failures: Vec::new(),
            checked: 0,
        };
        // String with embedded null byte and extreme length (1 MB)
        let mut hostile = Vec::with_capacity(1_000_000);
        hostile.extend(std::iter::repeat(b'x').take(999_999));
        hostile.push(0x00); // null byte
        let hostile_str = String::from_utf8(hostile).expect("must be valid UTF-8");
        // Should not panic or corrupt state
        rep.warn(hostile_str.clone());
        assert_eq!(rep.warnings.len(), 1);
        assert_eq!(rep.warnings[0], hostile_str);
    }
}
