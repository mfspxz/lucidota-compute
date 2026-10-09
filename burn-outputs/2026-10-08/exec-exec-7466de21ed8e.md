# Burn execution exec-7466de21ed8e

- ts: 2026-10-08T20:14:56Z
- lane: nvidia
- task_id: task-da2570f89773
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for chained in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: e2f48f94e89eba10
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 24767
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-7466de21ed8e"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-7466de21ed8e.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_chained {
    use super::*;
    use serde_json::{json, Map, Value};

    #[test]
    fn chained_empty() {
        let entries: Vec<Map<String, Value>> = vec![];
        let result = chained(entries);
        assert!(result.is_empty());
    }

    #[test]
    fn chained_single_correct_fields() {
        let mut entry = Map::new();
        entry.insert("foo".into(), json!("bar"));
        let mut entries = vec![entry];
        let result = chained(entries);
        assert_eq!(result.len(), 1);
        let rec = &result[0];
        assert_eq!(rec.get("schema"), Some(&json!(1)));
        assert_eq!(rec.get("prev_hash"), Some(&json!(crate::GENESIS)));
        let hash = rec.get("hash").expect("hash missing");
        assert!(hash.is_string());
        let mut expected = rec.clone();
        expected.remove("hash");
        let expected_hash = crate::canon::hash_record(&Value::Object(expected)).expect("hash failed");
        assert_eq!(hash, &json!(expected_hash));
    }

    #[test]
    fn chained_three_chain() {
        let entries = chained(vec![
            Map::new(),
            Map::new(),
            Map::new(),
        ]);
        assert_eq!(entries.len(), 3);
        assert_eq!(entries[0]["prev_hash"], json!(crate::GENESIS));
        assert_eq!(entries[1]["prev_hash"], entries[0]["hash"]);
        assert_eq!(entries[2]["prev_hash"], entries[1]["hash"]);
        for e in &entries {
            assert_eq!(e["schema"], json!(1));
        }
    }

    #[test]
    fn chained_overwrites_existing_keys() {
        let mut m = Map::new();
        m.insert("schema".into(), json!(999));
        m.insert("prev_hash".into(), json!("tampered"));
        m.insert("hash".into(), json!("wrong"));
        let mut entries = vec![m];
        let result = chained(entries);
        let rec = &result[0];
        assert_eq!(rec["schema"], json!(1));
        assert_eq!(rec["prev_hash"], json!(crate::GENESIS));
        assert!(rec["hash"].is_string());
        assert_ne!(rec["hash"], json!("wrong"));
    }

    #[test]
    fn chained_does_not_panic_on_empty_maps() {
        let entries = chained(vec![Map::new(), Map::new()]);
        assert_eq!(entries.len(), 2);
        for e in &
