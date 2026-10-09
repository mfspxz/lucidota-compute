# Burn execution exec-60a33024dc15

- ts: 2026-10-08T20:41:36Z
- lane: nvidia
- task_id: task-1b86effc6052
- kind: testgen_rs (round 7)
- objective: generate 6 unit tests for integrity in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 187b77b935e22b61
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 16120
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-60a33024dc15"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-60a33024dc15.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_integrity {
    use super::*;
    use crate::ledger;
    use std::collections::HashMap;

    fn make_entry(
        kind: &str,
        schema: &str,
        prev_hash: &str,
        hash: &str,
        recorded_at: &str,
        extra: HashMap<String, serde_json::Value>,
    ) -> Map<String, serde_json::Value> {
        let mut e: Map<String, serde_json::Value> = HashMap::new();
        e.insert("kind".into(), serde_json::Value::String(kind.into()));
        e.insert("schema".into(), serde_json::Value::String(schema.into()));
        e.insert("prev_hash".into(), serde_json::Value::String(prev_hash.into()));
        e.insert("hash".into(), serde_json::Value::String(hash.into()));
        e.insert("recorded_at".into(), serde_json::Value::String(recorded_at.into()));
        for (k, v) in extra {
            e.insert(k, v);
        }
        e
    }

    #[test]
    fn integrity_empty_entries() {
        let entries: [Map<String, serde_json::Value>; 0] = [];
        let mut rep = Report::new();
        integrity(&entries, &mut rep);
        assert_eq!(rep.checked, 0);
    }

    #[test]
    fn integrity_single_valid_entry() {
        // A genesis‑like entry where prev_hash equals its own hash makes the
        // chain trivially valid for the stub verifier used in tests.
        let entry = make_entry(
            "assertion",
            "test_schema",
            "deadbeef",
            "deadbeef",
            "2025-01-01T00:00:00Z",
            HashMap::new(),
        );
        let mut rep = Report::new();
        integrity(&[entry], &mut rep);
        assert_eq!(rep.checked, 1);
        // No failure messages should have been recorded.
        assert!(rep.failures.is_empty());
    }

    #[test]
    fn integrity_boundary_max_fields() {
        // Entry with all required fields plus additional arbitrary data.
        let mut extra = HashMap::new();
        extra.insert("foo".into(), serde_json::Value::String("bar".into()));
        extra.insert("num".into(), serde_json::Value::Number(42.into()));
        let entry = make_entry(
            "verification",
            "test_schema",
            "0000",
            "0000",
            "2025-12-31T23:59:59Z",
            extra,
        );
        let mut rep = Report::new();
        integrity(&[entry], &mut rep);
        assert_eq!(rep.checked, 1);
        assert!(rep.failures.is_empty());
    }

    #[test]
    fn integrity_missing_kind() {
        let mut entry = Map::new();
        entry.insert("schema".into(), serde_json::Value::String("s".into()));
        entry.insert("prev_hash".into(), serde_json::Value::String("p".into()));
        entry.insert("hash".into(), serde_json::Value::String("h".into()));
        entry.insert("recorded_at".into(), serde_json::Value::String("t".into()));
        let mut rep = Report::new();
        integrity(&[entry], &mut rep);
        assert_eq!(rep.checked, 1);
        // Expect a failure about missing "kind".
        assert!(rep
