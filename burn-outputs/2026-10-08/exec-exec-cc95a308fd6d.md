# Burn execution exec-cc95a308fd6d

- ts: 2026-10-08T20:51:29Z
- lane: nvidia
- task_id: task-5ac693774791
- kind: testgen_rs (round 10)
- objective: generate 6 unit tests for integrity in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 51184097042e1d5a
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 27018
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-cc95a308fd6d"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-cc95a308fd6d.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_integrity {
    use super::*;
    use std::collections::HashMap;
    use serde_json::{Map, Value};

    fn make_entry(
        kind: &str,
        schema: &str,
        prev_hash: &str,
        hash: &str,
        recorded_at: &str,
        actor: Option<&str>,
        claim_id: Option<&str>,
        state: Option<&str>,
    ) -> Map<String, Value> {
        let mut m = Map::new();
        m.insert("kind".to_string(), Value::String(kind.to_string()));
        m.insert("schema".to_string(), Value::String(schema.to_string()));
        m.insert("prev_hash".to_string(), Value::String(prev_hash.to_string()));
        m.insert("hash".to_string(), Value::String(hash.to_string()));
        m.insert("recorded_at".to_string(), Value::String(recorded_at.to_string()));
        if let Some(a) = actor {
            m.insert("actor".to_string(), Value::String(a.to_string()));
        }
        if let Some(c) = claim_id {
            m.insert("claim_id".to_string(), Value::String(c.to_string()));
        }
        if let Some(s) = state {
            m.insert("state".to_string(), Value::String(s.to_string()));
        }
        m
    }

    #[test]
    fn integrity_empty_input() {
        let entries: Vec<Map<String, Value>> = vec![];
        let mut rep = Report::default();
        integrity(&entries, &mut rep);
        assert_eq!(rep.checked, 0);
        // No failures expected
        assert!(rep.failures.is_empty());
    }

    #[test]
    fn integrity_single_valid_entry() {
        // Construct a minimal entry that should satisfy ledger::verify_chain (assume it accepts a genesis‑like hash)
        let entry = make_entry(
            "assertion",
            "test_schema",
            "0".repeat(64).as_str(),
            "1".repeat(64).as_str(),
            "2025-01-01T00:00:00Z",
            Some("alice"),
            Some("claim1"),
            Some("dim1"),
        );
        let entries = vec![entry];
        let mut rep = Report::default();
        integrity(&entries, &mut rep);
        assert_eq!(rep.checked, 1);
        assert!(rep.failures.is_empty());
    }

    #[test]
    fn integrity_boundary_many_entries() {
        let mut entries = Vec::new();
        for i in 0..1000 {
            let entry = make_entry(
                if i % 2 == 0 { "assertion" } else { "verification" },
                "test_schema",
                &format!("{:064}", i),
                &format!("{:064}", i + 1),
                "2025-01-01T00:00:00Z",
                Some("bob"),
                Some(&format!("claim{}", i)),
                Some("dim2"),
            );
            entries.push(entry);
        }
        let mut rep = Report::default();
        integrity(&entries, &mut rep);
        assert_eq!(rep.checked, 1000);
        assert!(rep.failures.is_empty());
    }

    #[test]
    fn integrity_missing_required_field() {
        let mut entry = Map::new();
        entry.insert("kind".to_string(), Value::String("assertion".to_stri
