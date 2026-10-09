# Burn execution exec-fafd64eba4ac

- ts: 2026-10-08T20:34:01Z
- lane: nvidia
- task_id: task-3800c013f615
- kind: testgen_rs (round 4)
- objective: generate 6 unit tests for chained in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: ec15dbc6972ae355
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 129019
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-fafd64eba4ac"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-fafd64eba4ac.txt

## Output excerpt

#[cfg(test)]
mod tests_chained {
    use super::*;
    use serde_json::{Map, Value};

    #[test]
    fn chained_empty() {
        let entries: Vec<Map<String, Value>> = Vec::new();
        let result = chained(entries);
        assert!(result.is_empty());
    }

    #[test]
    fn chained_single_entry_sets_fields() {
        let mut entry = Map::new();
        entry.insert("foo".into(), json!("bar"));
        let entries = vec![entry];
        let result = chained(entries);
        assert_eq!(result.len(), 1);
        let rec = &result[0];
        assert_eq!(rec.get("schema"), Some(&json!(1)));
        assert_eq!(rec.get("prev_hash"), Some(&json!(GENESIS)));
        let expected_hash = crate::canon::hash_record(&Value::Object(rec.clone())).unwrap();
        assert_eq!(rec.get("hash"), Some(&json!(expected_hash)));
    }

    #[test]
    fn chained_multiple_entries_chain_correctly() {
        let mut e1 = Map::new();
        e1.insert("a".into(), json!(1));
        let mut e2 = Map::new();
        e2.insert("b".into(), json!(2));
        let mut e3 = Map::new();
        e3.insert("c".into(), json!(3));
        let mut entries = vec![e1, e2, e3];
        let result = chained(entries);
        assert_eq!(result.len(), 3);
        assert_eq!(result[0]["prev_hash"], json!(GEN
