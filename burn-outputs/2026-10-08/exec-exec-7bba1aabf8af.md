# Burn execution exec-7bba1aabf8af

- ts: 2026-10-08T20:38:15Z
- lane: nvidia
- task_id: task-296c7f29f2cc
- kind: testgen_rs (round 6)
- objective: generate 6 unit tests for fail in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: a4ae82cd45a3a197
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14094
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-7bba1aabf8af"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-7bba1aabf8af.txt

## Output excerpt

#[cfg(test)]
mod tests_fail {
    use super::*;
    use serde_json::{Map, Value};

    #[test]
    fn test_fail_pushes_message() {
        let mut rep = Report::default();
        rep.fail("test".to_string());
        assert_eq!(rep.failures, vec!["test"]);
    }

    #[test]
    fn test_ok_when_no_failures() {
        let rep = Report::default();
        assert!(rep.ok());
    }

    #[test]
    fn test_ok_false_when_failure() {
        let mut rep = Report::default();
        rep.fail("oops".to_string());
        assert!(!rep.ok());
    }

    #[test]
    fn test_warn_pushes_message() {
        let mut rep = Report::default();
        rep.warn("warning".to_string());
        assert_eq!(rep.warnings, vec!["warning"]);
    }

    #[test]
    fn test_integrity_fails_on_missing_key() {
        let mut rep = Report::default();
        let mut e: Map<String, Value> = Map::new();
        e.insert("schema".to_string(), Value::String("S".into()));
        e.insert("prev_hash".to_string(), Value::String("0".repeat(64)));
        e.insert("hash".to_string(), Value::String("1".repeat(64)));
        e.insert("recorded_at".to_string(), Value::Number(0.into()));
        // missing "kind"
        integrity(&[e], &mut rep);
        assert!(rep.failures.iter().any(|msg| msg.contains("missing kind")));
    }

    #[test]
    fn test_semantics_adversarial_malformed_entries() {
        let mut rep = Report::default();
        // Entry where "actor" is a number (not a string) -> strf returns None -> treated as empty -> failure
        let mut e: Map<String, Value> = Map::new();
        e.insert("actor".to_string(), Value::Number(42.into()));
        e.insert("kind".to_string(), Value::String("assertion".into()));
        e.insert("state".to_string(), Value::String("foo".into())); // invalid dimension
        e.insert("claim_id".to_string(), Value::String("c1".into()));
        semantics(&[e], &mut rep);
        // Expect at least two failures: empty actor and invalid dimension
        assert!(rep.failures.iter().any(|msg| msg.contains("empty actor")));
        assert!(rep.failures.iter().any(|msg| msg.contains("invalid dimension")));
    }
}
