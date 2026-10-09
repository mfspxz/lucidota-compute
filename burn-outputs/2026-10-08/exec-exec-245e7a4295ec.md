# Burn execution exec-245e7a4295ec

- ts: 2026-10-08T20:53:32Z
- lane: nvidia
- task_id: task-2d3ea308b7e1
- kind: testgen_rs (round 10)
- objective: generate 6 unit tests for find_id in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 7816dd0b5a726043
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 24476
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-245e7a4295ec"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-245e7a4295ec.txt

## Output excerpt

#[cfg(test)]
mod tests_find_id {
    use super::find_id;
    use crate::store::{KINDS, write};
    use serde_json::{Map, Value};

    fn make_entry(kind: &str, id_val: &str) -> Map<String, Value> {
        let mut m = Map::new();
        m.insert("id".to_string(), Value::String(id_val.to_string()));
        m
    }

    #[test]
    fn test_find_id_returns_none_when_store_empty() {
        assert_eq!(find_id("nonexistent").unwrap(), None);
    }

    #[test]
    fn test_find_id_finds_entry_in_first_kind() {
        let kind = KINDS[0].0;
        let id = "test-id-1";
        let entry = make_entry(kind, id);
        write(kind, entry).expect("write succeeded");
        let res = find_id(id).unwrap().expect("should find entry");
        assert_eq!(res.0, kind);
        assert_eq
