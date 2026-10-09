# Burn execution exec-8640431ebbc0

- ts: 2026-10-08T20:35:17Z
- lane: nvidia
- task_id: task-9182df92c218
- kind: testgen_rs (round 5)
- objective: generate 6 unit tests for integrity in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 0d407ebcd3ddf3cb
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 24314
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-8640431ebbc0"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-8640431ebbc0.txt

## Output excerpt

Internal reasoning: brief plan for tests covering happy‑path, boundary, error, and adversarial cases, using a helper to construct entries and checking Report fields.

```rust
#[cfg(test)]
mod tests_integrity {
    use super::super::audit::{integrity, Report};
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
        let mut e = Map::new();
        e.insert("kind".to_string(), Value::String(kind.to_string()));
        e.insert("schema".to_string(), Value::String(schema.to_string()));
        e.insert("prev_hash".to_string(), Value::String(prev_hash.to_string()));
        e.insert("hash".to_string(), Value::String(hash.to_string()));
        e.insert("recorded_at".to_string(), Value::String(recorded_at.to_string()));
        if let Some(cid) = claim_id {
            e.insert("claim_id".to_string(), Value::String(cid.to_string()));
        }
        if let Some(dim) = state {
            e.insert("state".to_string(), Value::String(dim.to_string()));
        }
        e
    }

    #[test]
    fn integrity_empty_is_ok() {
        let entries: Vec<Map<String, Value>> = vec![];
        let mut rep = Report::default();
        integrity(&entries, &mut rep);
        assert_eq!(rep.checked, 0);
        assert!(rep.failures.is_empty());
    }

    #[test]
    fn integrity_single_valid_entry() {
        let entry = make_entry(
            "assertion",
            "http://example.com/schema",
            "",
            "hash1",
            "2025-01-01T00:00:00Z",
            Some("claim1"),
            Some("dim1"),
        );
        let mut rep = Report::default();
        integrity(&[entry], &mut rep);
        assert_eq!(rep.checked, 1);
        assert!(rep.failures.is_empty());
    }

    #[test]
    fn integrity_boundary_max_fields() {
        let mut
