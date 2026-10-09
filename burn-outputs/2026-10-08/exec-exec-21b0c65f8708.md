# Burn execution exec-21b0c65f8708

- ts: 2026-10-08T21:19:48Z
- lane: nvidia
- task_id: task-89865edfd25a
- kind: testgen_rs (round 18)
- objective: generate 6 unit tests for find_id in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 49e380caab12f171
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=no, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 27770
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-21b0c65f8708"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-21b0c65f8708.txt

## Output excerpt

#[cfg(test)]
mod tests_find_id {
    use super::*;
    use crate::store;
    use serde_json::{json, Map, Value};

    #[test]
    fn test_find_id_not_found() {
        assert_eq!(find_id("nonexistent").unwrap(), None);
    }

    #[test]
    fn test_find_id_found() {
        let kind = "principle";
        let id = "test-id";
        let mut entry: Map<String, Value> = Map::new();
        entry.insert("id".to_string(), json!(id));
        entry.insert("statement".to_string(), json!("test stmt"));
        // Insert the entry into the store
        store::write_strict(kind, &vec![entry]).expect("write succeeded");
        let result = find_id(id).expect("find succeeded");
        assert_eq!(result, Some((kind.to_string(), entry)));
    }

    #[test]
    fn test_find_id_boundary_empty_string() {
        let kind = "principle";
        let id = "";
        let mut entry: Map<String, Value> = Map::new();
        entry.insert("id".to_string(), json!(id));
        entry.insert("statement".to_string(), json!("empty"));
        store::write_strict(kind, &vec![entry]).expect("write");
        assert_eq!(find_id("").unwrap(), Some((kind.to_string(), entry)));
    }

    #[test]
    fn test_find_id_store_error_propagates() {
        // Force a store failure via an environment variable the store respects.
        std::env::set_var("CANON_STORE_FAIL", "1");
        let err = find_id("any").unwrap_err();
        assert!(err.is_err()); // Should propagate StoreError
        std::env::remove_var("CANON_STORE_FAIL");
    }

    #[test]
    fn test_find_id_adversarial_id_with_control_chars() {
        let id = "id\x00with\x07ctrl";
        // Should not panic; treat as a literal lookup.
        let res = find_id(id);
        assert!(res.is_ok());
        assert_eq!(res.unwrap(), None);
    }
}
