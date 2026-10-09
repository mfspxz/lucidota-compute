# Burn execution exec-f3474a772fb7

- ts: 2026-10-08T21:01:15Z
- lane: nvidia
- task_id: task-7387274fdd5a
- kind: testgen_rs (round 13)
- objective: generate 6 unit tests for integrity in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: a8554cfec24c2a3f
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 24975
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-f3474a772fb7"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-f3474a772fb7.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_integrity {
    use super::*;
    use std::collections::HashMap;
    use serde_json::Value;

    /// Helper to build a minimal entry map.
    fn entry(
        kind: &str,
        schema: &str,
        prev_hash: Option<String>,
        hash: String,
        recorded_at: &str,
        claim_id: Option<String>,
        state: Option<String>,
        actor: Option<String>,
    ) -> HashMap<String, Value> {
        let mut m = HashMap::new();
        m.insert("kind".to_string(), Value::String(kind.to_string()));
        m.insert("schema".to_string(), Value::String(schema.to_string()));
        if let Some(ph) = prev_hash {
            m.insert("prev_hash".to_string(), Value::String(ph));
        }
        m.insert("hash".to_string(), Value::String(hash));
        m.insert("recorded_at".to_string(), Value::String(recorded_at.to_string()));
        if let Some(cid) = claim_id {
            m.insert("claim_id".to_string(), Value::String(cid));
        }
        if let Some(st) = state {
            m.insert("state".to_string(), Value::String(st));
        }
        if let Some(act) = actor {
            m.insert("actor".to_string(), Value::String(act));
        }
        m
    }

    #[test]
    fn integrity_empty_is_ok() {
        let entries: Vec<HashMap<String, Value>> = vec![];
        let mut rep = Report::new();
        integrity(&entries, &mut rep);
        assert_eq!(rep.checked, 0);
        assert!(rep.failures.is_empty());
    }

    #[test]
    fn integrity_single_valid_entry_passes() {
        // A single entry with a dummy hash; verify_chain on a slice of length 1 is assumed to succeed.
        let entries = vec![entry(
            "assertion",
            "test_schema",
            None,
            "dummy_hash_0",
            "2025-01-01T00:00:00Z",
            Some("cid1".to_string()),
            Some("dim1".to_string()),
            Some("actor".to_string()),
        )];
        let mut rep = Report::new();
        integrity(&entries, &mut rep);
        assert_eq!(rep.checked, 1);
        assert!(rep.failures.is_empty());
    }

    #[test]
    fn integrity_two_entries_with_matching_chain_passes() {
        // Build a simple chain: second.prev_hash == first.hash
        let first_hash = "hash_first";
        let second_hash = "hash_second";
        let entries = vec![
            entry(
                "assertion",
                "test_schema",
                None,
                first_hash.to_string(),
                "2025-01-01T00:00:00Z",
                Some("cid1".to_string()),
                Some("dim1".to_string()),
                Some("actor".to_string()),
            ),
            entry(
                "verification",
                "test_schema",
                Some(first_hash.to_string()),
                second_hash.to_string(),
                "2025-01-01T00:00:01Z",
                Some("cid1".to_string()),
                Some("dim1".to_string()),
                Some("actor".to_
