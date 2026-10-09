# Burn execution exec-44e7d640b055

- ts: 2026-10-08T21:04:30Z
- lane: nvidia
- task_id: task-4f163ef617b4
- kind: testgen_rs (round 14)
- objective: generate 6 unit tests for integrity in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 22d79e436d733275
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 22019
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-44e7d640b055"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-44e7d640b055.txt

## Output excerpt

#[cfg(test)]
mod tests_integrity {
    use super::*;
    use indexmap::Map;
    use serde_json::Value;

    fn make_entry(
        kind: &str,
        schema: &str,
        prev_hash: &str,
        hash: &str,
        recorded_at: &str,
        claim_id: Option<&str>,
        state: Option<&str>,
        actor: Option<&str>,
    ) -> Map<String, Value> {
        let mut e = Map::new();
        e.insert("kind".to_string(), Value::String(kind.into()));
        e.insert("schema".to_string(), Value::String(schema.into()));
        e.insert("prev_hash".to_string(), Value::String(prev_hash.into()));
        e.insert("hash".to_string(), Value::String(hash.into()));
        e.insert("recorded_at".to_string(), Value::String(recorded_at.into()));
        if let Some(v) = claim_id {
            e.insert("claim_id".to_string(), Value::String(v.into()));
        }
        if let Some(v) = state {
            e.insert("state".to_string(), Value::String(v.into()));
        }
        if let Some(v) = actor {
            e.insert("actor".to_string(), Value::String(v.into()));
        }
        e
    }

    #[test]
    fn test_integrity_empty() {
        let mut rep = Report::default();
        integrity(&[], &mut rep);
        assert_eq!(rep.checked, 0);
        assert!(rep.failures.is_empty());
    }

    #[test]
    fn test_integrity_single_valid() {
        let mut rep = Report::default();
        let e = make_entry(
            "assertion",
            "http://example.com/schema",
            "0000000000000000000000000000000000000000000000000000000000000000",
            "1111111111111111111111111111111111111111111111111111111111111111",
            "2025-01-01T00:00:00Z",
            Some("claim1"),
            Some("dimA"),
            Some("actorX"),
        );
        integrity(&[e], &mut rep);
        assert_eq!(rep.checked, 1);
        assert!(rep.failures.is_empty());
    }

    #[test]
    fn test_integrity_boundary_max_fields() {
        let mut rep = Report::default();
        let mut e = Map::new();
        e.insert("kind".to_string(), Value::String("assertion".into()));
        e.insert("schema".to_string(), Value::String("s".into()));
        e.insert("prev_hash".to_string(), Value::String("0".repeat(64)));
        e.insert("hash".to_string(), Value::String("1".repeat(64)));
        e.insert("recorded_at".to_string(), Value::String("2025-01-01T00:00:00Z".into()));
        e.insert("claim_id".to_string(), Value::String("c".into()));
        e.insert("state".to_string(), Value::String("dimA".into()));
        e.insert("actor".to_string(), Value::String("a".into()));
        // add extra fields to stress map handling
        for i in 0..100 {
            e.insert(format!("extra_{}", i), Value::String("x".repeat(10)));
        }
        integrity(&[e], &mut rep);
        assert_eq!(rep.checked, 1);
        assert!(rep.failures.is_empty());
    }

    #[test]
    fn test_integrity_missing_kind() {
        let mut rep = Report::default();
        let m
