# Burn execution exec-002a6d3913fc

- ts: 2026-10-08T20:48:34Z
- lane: nvidia
- task_id: task-59e856ced418
- kind: testgen_rs (round 9)
- objective: generate 6 unit tests for chained in bundle.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 916ce3b8507f8764
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 31998
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-002a6d3913fc"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-002a6d3913fc.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_chained {
    #[macro_use]
    extern crate serde_json;
    use super::*;
    use crate::canon::hash_record;
    use serde_json::{Map, Value};

    #[test]
    fn chained_empty_input() {
        let entries: Vec<Map<String, Value>> = Vec::new();
        let result = chained(entries);
        assert!(result.is_empty());
    }

    #[test]
    fn chained_single_entry_sets_expected_fields() {
        let mut entry = Map::new();
        entry.insert("foo".into(), json!(42));
        let entries = chained(vec![entry]);
        assert_eq!(entries.len(), 1);
        let e = &entries[0];
        assert_eq!(e.get("schema"), Some(&json!(1)));
        assert_eq!(e.get("prev_hash"), Some(&json!(crate::GENESIS)));
        let expected_hash = hash_record(&Value::Object(e.clone())).unwrap();
        assert_eq!(e.get("hash"), Some(&json!(expected_hash)));
    }

    #[test]
    fn chained_three_entries_forms_proper_chain() {
        let mut claim = Map::new();
        claim.insert("type".into(), json!("claim"));
        claim.insert("id".into(), json!("c1"));
        claim.insert("text".into(), json!("t"));
        let mut assertion = Map::new();
        assertion.insert("type".into(), json!("assertion"));
        assertion.insert("id".into(), json!("x"));
        assertion.insert("claim_id".into(), json!("c1"));
        assertion.insert("state".into(), json!("implemented"));
        assertion.insert("evidence".into(), json!("e"));
        let mut verification = Map::new();
        verification.insert("type".into(), json!("verification"));
        verification.insert("id".into(), json!("y"));
        verification.insert("claim_id".into(), json!("c1"));
        verification.insert("state".into(), json!("implemented"));
        verification.insert("result".into(), json!("pass"));
        verification.insert("exit_code".into(), json!(0));
        verification.insert("duration_ms".into(), json!(1));
        verification.insert
