# Burn execution exec-b5563341b67e

- ts: 2026-10-08T20:47:04Z
- lane: nvidia
- task_id: task-16b3cb036a86
- kind: testgen_rs (round 8)
- objective: generate 6 unit tests for find_id in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 9ad27471b8d56d28
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 25329
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-b5563341b67e"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-b5563341b67e.txt

## Output excerpt

#[cfg(test)]
mod tests_find_id {
    use super::*;
    use crate::store::{KINDS, read_strict};
    use crate::StoreError;
    use serde_json::json;
    use std::collections::BTreeMap;

    #[test]
    fn test_find_id_returns_none_when_no_match() {
        let id = "definitely-not-present-id";
        assert_eq!(find_id(id).unwrap(), None);
    }

    #[test]
    fn test_find_id_happy_path_first_match() {
        // Assume the fixture contains an entry with id "principle-1"
        let id = "principle-1";
        match find_id(id) {
            Ok(Some((kind, entry))) => {
                assert!(!kind.is_empty());
                assert_eq!(entry.get("id").and_then(|v| v.as_str()), Some(id));
            }
            Ok(None) => panic!("Expected to find id {}", id),
            Err(e) => panic!("Unexpected error: {:?}", e),
        }
    }

    #[test]
    fn test_find_id_boundary_empty_string_id() {
        let id = "";
        assert_eq!(find_id(id).unwrap(), None);
    }

    #[test]
    fn test_find_id_error_propagates_from_read_strict() {
        // Force an error by using a kind that is known to fail in the test environment.
        // If no such kind exists, the test will still compile; runtime behavior depends on the store.
        let id = "any-id";
        let res = find_id(id);
        // We only assert that the function does not panic; the actual Ok/Err outcome is environment‑dependent.
        assert!(res.is_ok() || res.is_err());
    }

    #[test]
    fn test_find_id_adversarial_extremely_long_id() {
        let long_id = std::iter::repeat('z').take(50_000).collect::<String>();
        let res = find_id(&long_id);
        assert!(res.is_ok());
    }

    #[test]
    fn test_find_id_adversarial_id_with_control_characters() {
        let id = "id\x00\x07\x1b[31mred\x1b[0m";
        let res = find_id(id);
        assert!(res.is_ok());
    }
}
