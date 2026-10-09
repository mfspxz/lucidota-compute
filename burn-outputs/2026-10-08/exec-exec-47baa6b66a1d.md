# Burn execution exec-47baa6b66a1d

- ts: 2026-10-08T20:25:38Z
- lane: nvidia
- task_id: task-2481c5966225
- kind: testgen_rs (round 2)
- objective: generate 6 unit tests for integrity in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 918cdfd73e9912ae
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 26125
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-47baa6b66a1d"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-47baa6b66a1d.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_integrity {
    use super::*;
    use std::collections::HashMap;

    fn make_entry(
        kind: &str,
        schema: &str,
        prev_hash: &str,
        hash: &str,
        recorded_at: &str,
        claim_id: Option<&str>,
        state: Option<&str>,
        actor: Option<&str>,
    ) -> HashMap<String, Value> {
        let mut e = HashMap::new();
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
        if let Some(act) = actor {
            e.insert("actor".to_string(), Value::String(act.to_string()));
        }
        e
    }

    #[test]
    fn test_integrity_empty() {
        let mut rep = Report::new();
        integrity(&[], &mut rep);
        assert_eq!(rep.checked, 0);
        assert!(rep.failures.is_empty());
    }

    #[test]
    fn test_integrity_single_valid_entry() {
        let entry = make_entry(
            "assertion",
            "schema1",
            "0000000000000000000000000000000000000000000000000000000000000000",
            "0000000000000000000000000000000000000000000000000000000000000000",
            "2025-01-01T00:00:00Z",
            Some("claim1"),
            Some("dimA"),
            Some("alice"),
        );
        let mut rep = Report::new();
        integrity(&[entry], &mut rep);
        assert_eq!(rep.checked, 1);
        assert!(rep.failures.is_empty());
    }

    #[test]
    fn test_integrity_multiple_valid_entries_boundary() {
        let mut entries = Vec::new();
        let mut prev = "0000000000000000000000000000000000000000000000000000000000000000";
        for i in 0..10 {
            let hash = format!("{:064x}", i as u64);
            let entry = make_entry(
                "assertion",
                "schema1",
                prev,
                &hash,
                "2025-01-01T00:00:00Z",
                Some(&format!("claim{}", i)),
                Some("dimA"),
                Some("alice"),
            );
            entries.push(entry);
            prev = &hash;
        }
        let mut rep = Report::new();
        integrity(&entries, &mut rep);
        assert_eq!(rep.checked, 10);
        assert!(rep.failures.is_empty());
    }

    #[test]
    fn test_integrity_missing_required_field() {
        let mut entry = HashMap::new();
        entry.insert("kind".to_string(), Value::String("assertion".to_string()));
        // omit "schema"
        entry.insert("prev_hash".to_string(
