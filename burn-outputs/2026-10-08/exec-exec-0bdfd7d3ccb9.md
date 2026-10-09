# Burn execution exec-0bdfd7d3ccb9

- ts: 2026-10-08T20:40:36Z
- lane: nvidia
- task_id: task-e661491ede17
- kind: testgen_rs (round 6)
- objective: generate 6 unit tests for find_id in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 3b50e711d3dbfd3b
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 25212
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-0bdfd7d3ccb9"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-0bdfd7d3ccb9.txt

## Output excerpt

#[cfg(test)]
mod tests_find_id {
    use super::*;
    use crate::store;
    use std::collections::BTreeMap;

    #[test]
    fn find_id_returns_none_when_store_empty() {
        assert_eq!(find_id("nonexistent").unwrap(), None);
    }

    #[test]
    fn find_id_returns_some_when_entry_exists() {
        let mut kv = BTreeMap::new();
        kv.insert("id".to_string(), "test-id".to_string());
        kv.insert("statement".to_string(), "test statement".to_string());
        // Minimal required fields for a principle entry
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

        let _ = super::cmd_add_principle(&kv); // ignore exit code, assume write succeeds

        match find_id("test-id").unwrap() {
            Some((kind, entry)) => {
                assert_eq!(kind, "principle");
                assert_eq!(entry.get("id").and_then(|v| v.as_str()), Some("test-id"));
            }
            None => panic!("Expected Some"),
        }
    }

    #[test]
    fn find_id_boundary_empty_id() {
        let mut kv = BTreeMap::new();
        kv.insert("id".to_string(), "".to_string());
        kv.insert("statement".to_string(), "stmt".to_string());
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

        let _ = super::cmd_add_principle(&kv);
        assert_eq!(find_id("").unwrap(), None);
    }

    #[test]
    fn find_id_propagates_store_error() {
        // Force a store error via injection point assumed in test build
        store::set_inject_error(true);
        let res = find_id("any-id");
        assert!(res.is_err());
        store::set_inject_error(false);
    }

    #[test]
    fn find_id_adversarial_weird_ids() {
        // Very long ID
        let long_id = std::iter::repeat('a').take(10_000).collect::<String>();
        assert_eq!(find_id(&long_id).unwrap(), None);

        // ID with slash-like separators
        let weird = "
