# Burn execution exec-5ffa3c8edaea

- ts: 2026-10-08T20:31:11Z
- lane: nvidia
- task_id: task-e9b87976a594
- kind: testgen_rs (round 3)
- objective: generate 6 unit tests for find_id in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 1419cceb5d2ec466
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 41899
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-5ffa3c8edaea"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-5ffa3c8edaea.txt

## Output excerpt

#[cfg(test)]
mod tests_find_id {
    use super::*;
    use std::collections::BTreeMap;
    use std::env;

    #[test]
    fn test_find_id_returns_none_when_not_present() {
        assert_eq!(find_id("nonexistent_id").unwrap(), None);
    }

    #[test]
    fn test_find_id_returns_some_after_insert() {
        let mut kv = BTreeMap::new();
        kv.insert("id".to_string(), "test-id".to_string());
        kv.insert("statement".to_string(), "test statement".to_string());
        kv.insert("scope".to_string(), "".to_string());
        kv.insert("authority".to_string(), "".to_string());
        kv.insert("enforcement_point".to_string(), "".to_string());
        kv.insert("violation_behavior".to_string(), "".to_string());
        kv.insert("evidence_method".to_string(), "".to_string());
        kv.insert("severity".to_string(), "".to_string());
        kv.insert("status".to_string(), "".to_string());
        kv.insert("rationale".to_string(), "".to_string());
        kv.insert("rfc_ref".to_string(), "".to_string());
        kv.insert("supersedes".to_string(), "".to_string());
        let _ = cmd_add_principle(&kv);
        assert_eq!(find_id("test-id").unwrap().unwrap().0, "test-id");
    }

    #[test]
    fn test_find_id_boundary_whitespace_does_not_match() {
        let id_with_space = " id";
        assert_eq!(find_id(id_with_space).unwrap(), None);
        // Ensure exact match works when inserted without space
        let mut kv = BTreeMap::new();
        kv.insert("id".to_string(), "id".to_string());
        kv.insert("statement".to_string(), "s".to_string());
        kv.insert("scope".to_string(), "".to_string());
        kv.insert("authority".to_string(), "".to_string());
        kv.insert("enforcement_point".to_string(), "".to_string());
        kv.insert("violation_behavior".to_string(), "".to_string());
        kv.insert("evidence
