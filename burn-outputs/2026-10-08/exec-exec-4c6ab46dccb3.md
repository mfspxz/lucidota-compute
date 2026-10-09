# Burn execution exec-4c6ab46dccb3

- ts: 2026-10-08T21:04:21Z
- lane: nvidia
- task_id: task-dc3f3a6e4e69
- kind: testgen_rs (round 14)
- objective: generate 6 unit tests for fail in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 409e8b3f5b77ca09
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 20095
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-4c6ab46dccb3"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-4c6ab46dccb3.txt

## Output excerpt

#[cfg(test)]
mod tests_fail {
    use super::*;
    use serde_json::{Map, Value};

    fn make_entry(
        kind: &str,
        schema: &str,
        prev_hash: &str,
        hash: &str,
        recorded_at: &str,
        actor: Option<&str>,
        state: Option<&str>,
        claim_id: Option<&str>,
    ) -> Map<String, Value> {
        let mut m = Map::new();
        m.insert("kind".to_string(), Value::String(kind.into()));
        m.insert("schema".to_string(), Value::String(schema.into()));
        m.insert("prev_hash".to_string(), Value::String(prev_hash.into()));
        m.insert("hash".to_string(), Value::String(hash.into()));
        m.insert("recorded_at".to_string(), Value::String(recorded_at.into()));
        if let Some(a) = actor {
            m.insert("actor".to_string(), Value::String(a.into()));
        }
        if let Some(s) = state {
            m.insert("state".to_string(), Value::String(s.into()));
        }
        if let Some(c) = claim_id {
            m.insert("claim_id".to_string(), Value::String(c.into()));
        }
        m
    }

    #[test]
    fn test_report_ok_initial() {
        let mut rep = Report::default();
        assert!(rep.ok());
    }

    #[test]
    fn test_report_fail_increments() {
        let mut rep = Report::default();
        rep.fail("fail".into());
        assert!(!rep.ok());
        assert_eq!(rep.failures.len(), 1);
    }

    #[test]
    fn test_report_warn_does_not_affect_ok() {
        let mut rep = Report::default();
        rep.warn("warn".into());
        assert!(rep.ok());
        assert_eq!(rep.warnings.len(), 1);
    }

    #[test]
    fn test_integrity_missing_field() {
        let mut rep = Report::default();
        let mut entry = make_entry("assertion", "schema", "prev", "hash", "2024-01-01", Some("actor"), None, None);
        entry.remove("kind");
        integrity(&[entry], &mut rep);
        assert!(!rep.ok());
        assert!(rep.failures.iter().any(|f| f.contains("missing kind")));
    }

    #[test]
    fn test_semantics_invalid_dimension() {
        let mut rep = Report::default();
        let entry = make_entry(
            "assertion",
            "schema",
            "prev",
            "hash",
            "2024-01-01",
            Some("actor"),
            Some("invalid_dim"),
            Some("cid1"),
        );
        semantics(&[entry], &mut rep);
        assert!(!rep.ok());
        assert!(rep.failures.iter().any(|f| f.contains("invalid dimension")));
    }

    #[test]
    fn test_adversarial_long_actor_string() {
        let mut rep = Report::default();
        let long_actor = "a".repeat(10_000);
        let entry = make_entry(
            "assertion",
            "schema",
            "prev",
            "hash",
            "2024-01-01",
            Some(&long_actor),
            None,
            None,
        );
        semantics(&[entry], &mut rep);
        assert!(rep.ok());
    }
}
