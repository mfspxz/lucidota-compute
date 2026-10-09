# Burn execution exec-50dc8e96421e

- ts: 2026-10-08T20:44:42Z
- lane: nvidia
- task_id: task-8b0762c44623
- kind: testgen_rs (round 8)
- objective: generate 6 unit tests for warn in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 8c40e2bca81ed45d
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 12372
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-50dc8e96421e"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-50dc8e96421e.txt

## Output excerpt

#[cfg(test)]
mod tests_warn {
    use super::*;
    use serde_json::{Map, Value};

    #[test]
    fn test_warn_single() {
        let mut rep = Report {
            warnings: Vec::new(),
            failures: Vec::new(),
            checked: 0,
        };
        rep.warn("first".to_string());
        assert_eq!(rep.warnings.len(), 1);
        assert_eq!(rep.warnings[0], "first");
    }

    #[test]
    fn test_warn_multiple() {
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
    fn test_warn_empty_string() {
        let mut rep = Report {
            warnings: Vec::new(),
            failures: Vec::new(),
            checked: 0,
        };
        rep.warn("".to_string());
        assert_eq!(rep.warnings.len(), 1);
        assert_eq!(rep.warnings[0], "");
    }

    #[test]
    fn test_warn_does_not_affect_ok() {
        let mut rep = Report {
            warnings: Vec::new(),
            failures: Vec::new(),
            checked: 0,
        };
        rep.warn("note".to_string());
        rep.warn("another".to_string());
        assert!(rep.ok());
    }

    #[test]
    fn test_warn_after_failure() {
        let mut rep = Report {
            warnings: Vec::new(),
            failures: Vec::new(),
            checked: 0,
        };
        // Create an entry missing required keys to trigger a failure in integrity.
        let mut bad: Map<String, Value> = Map::new();
        bad.insert("kind".to_string(), Value::String("assertion".to_string()));
        // Omit "schema", "prev_hash", "hash", "recorded_at"
        let entries = vec![bad];
        integrity(&entries, &mut rep);
        assert!(!rep.ok(), "expected failure from integrity");
        rep.warn("advisory".to_string());
        assert_eq!(rep.warnings.len(), 1);
        assert_eq!(rep.warnings[0], "advisory");
        // Failure should still be present.
        assert!(!rep.failures.is_empty());
    }

    #[test]
    fn test_warn_adversarial_long_input() {
        let mut rep = Report {
            warnings: Vec::new(),
            failures: Vec::new(),
            checked: 0,
        };
        let long = "x".repeat(10_000);
        rep.warn(long.clone());
        assert_eq!(rep.warnings.len(), 1);
        assert_eq!(rep.warnings[0], long);
        // Ensure no panic occurred; length check confirms the string was stored intact.
        assert_eq!(rep.warnings[0].len(), 10_000);
    }
}
