# Burn execution exec-3529211aa55c

- ts: 2026-10-08T20:44:52Z
- lane: nvidia
- task_id: task-15a22ac6b9c1
- kind: testgen_rs (round 8)
- objective: generate 6 unit tests for integrity in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: c4f827af02d39703
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 17326
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-3529211aa55c"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-3529211aa55c.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_integrity {
    use super::*;
    use serde_json::{Map, Value};

    fn make_entry(
        kind: &str,
        schema: &str,
        prev_hash: &str,
        hash: &str,
        recorded_at: &str,
        claim_id: Option<&str>,
        state: Option<&str>,
    ) -> Map<String, Value> {
        let mut m = Map::new();
        m.insert("kind".to_string(), Value::String(kind.into()));
        m.insert("schema".to_string(), Value::String(schema.into()));
        m.insert("prev_hash".to_string(), Value::String(prev_hash.into()));
        m.insert("hash".to_string(), Value::String(hash.into()));
        m.insert("recorded_at".to_string(), Value::String(recorded_at.into()));
        if let Some(cid) = claim_id {
            m.insert("claim_id".to_string(), Value::String(cid.into()));
        }
        if let Some(dim) = state {
            m.insert("state".to_string(), Value::String(dim.into()));
        }
        m
    }

    #[test]
    fn integrity_empty() {
        let mut rep = Report::new();
        let entries: Vec<Map<String, Value>> = vec![];
        integrity(&entries, &mut rep);
        assert_eq!(rep.checked, 0);
        assert!(rep.fails.is_empty());
    }

    #[test]
    fn integrity_single_valid() {
        let mut rep = Report::new();
        let e = make_entry(
            "assertion",
            "schema1",
            "hash0",
            "hash0",
            "2024-01-01T00:00:00Z",
            Some("claim1"),
            Some("dimA"),
        );
        integrity(&[e], &mut rep);
        assert_eq!(rep.checked, 1);
        assert!(rep.fails.is_empty());
    }

    #[test]
    fn integrity_chain_valid_two() {
        let mut rep = Report::new();
        let e1 = make_entry(
            "assertion",
            "schema1",
            "hash0",
            "hash1",
            "2024-01-01T00:00:00Z",
            Some("claim1"),
            Some("dimA"),
        );
        let e2 = make_entry(
            "verification",
            "schema1",
            "hash1",
            "hash2",
            "2024-01-01T00:00:01Z",
            Some("claim1"),
            Some("dimA"),
        );
        integrity(&[e1, e2], &mut rep);
        assert_eq!(rep.checked, 2);
        assert!(rep.fails.is_empty());
    }

    #[test]
    fn integrity_missing_field() {
        let mut rep = Report::new();
        let mut m = Map::new();
        m.insert("schema".to_string(), Value::String("s".into()));
        m.insert("prev_hash".to_string(), Value::String("h".into()));
        m.insert("hash".to_string(), Value::String("h".into()));
        m.insert("recorded_at".to_string(), Value::String("t".into()));
        let entries = vec![m];
        integrity(&entries, &mut rep);
        assert_eq!(rep.checked, 1);
        assert!(rep.fails.iter().any(|f| f.contains("missing kind")));
    }

    #[test]
    fn integrity_chain_failure() {
        let mut rep = Report::new();
        let e1 = make_entry(
            "assertion",
   
