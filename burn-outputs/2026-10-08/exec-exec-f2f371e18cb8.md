# Burn execution exec-f2f371e18cb8

- ts: 2026-10-08T20:11:33Z
- lane: nvidia
- task_id: task-e379f0523b97
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for integrity in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 849af7e3d78a547f
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 27819
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-f2f371e18cb8"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-f2f371e18cb8.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_integrity {
    use super::{integrity, Report};
    use serde_json::{Map, Value};

    fn make_entry(idx: usize, prev_hash: &str) -> Map<String, Value> {
        let mut e = Map::new();
        e.insert("kind".to_string(), Value::String("assertion".to_string()));
        e.insert("schema".to_string(), Value::String("test_schema".to_string()));
        e.insert("prev_hash".to_string(), Value::String(prev_hash.to_string()));
        // simple deterministic hash for chaining
        e.insert("hash".to_string(), Value::String(format!("hash{}", idx).to_string()));
        e.insert(
            "recorded_at".to_string(),
            Value::String("2024-01-01T00:00:00Z".to_string()),
        );
        e
    }

    #[test]
    fn test_integrity_empty_vec() {
        let entries: [Map<String, Value>; 0] = [];
        let mut rep = Report::default();
        integrity(&entries, &mut rep);
        assert_eq!(rep.checked, 0);
        assert!(rep.fails.is_empty());
    }

    #[test]
    fn test_integrity_single_valid_entry() {
        let entries = vec![make_entry(0, "0")];
        let mut rep = Report::default();
        integrity(&entries, &mut rep);
        assert_eq!(rep.checked, 1);
        // Assuming the simple chain passes verification
        assert!(rep.fails.is_empty());
    }

    #[test]
    fn test_integrity_two_valid_entries_chain() {
        let mut entries = Vec::new();
        let prev = "0";
        for i in 0..2 {
            let entry = make_entry(i, prev);
            let hash = entry
                .get("hash")
                .and_then(|v| v.as_str())
                .unwrap_or("")
                .to_string();
            entries.push(entry);
            let prev = &hash;
        }
        let mut rep = Report::default();
        integrity(&entries, &mut rep);
        assert_eq!(rep.checked, 2);
        assert!(rep.fails.is_empty());
    }

    #[test]
    fn test_integrity_missing_field_kind() {
        let mut e = Map::new();
        e.insert("schema".to_string(), Value::String("s".to_string()));
        e.insert("prev_hash".to_string(), Value::String("0".to_string()));
        e.insert("hash".to_string(), Value::String("h1".to_string()));
        e.insert("recorded_at".to_string(), Value::String("t".to_string()));
        let entries = vec![e];
        let mut rep = Report::default();
        integrity(&entries, &mut rep);
        assert_eq!(rep.checked, 1);
        assert!(!rep.fails.is_empty());
        assert!(rep.fails[0].contains("missing kind"));
    }

    #[test]
    fn test_integrity_missing_field_hash() {
        let mut e = Map::new();
        e.insert("kind".to_string(), Value::String("assertion".to_string()));
        e.insert("schema".to_string(), Value::String("s".to_string()));
        e.insert("prev_hash".to_string(), Value::String("0".to_string()));
        // hash omitted
        e.insert("recorded_at".to_string(), Value::String("t".to_string()));
        let entries = vec![e];
 
