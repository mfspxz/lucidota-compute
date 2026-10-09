# Burn execution exec-fe366a99a6f7

- ts: 2026-10-08T20:27:34Z
- lane: nvidia
- task_id: task-a77a1aa57ffe
- kind: testgen_rs (round 2)
- objective: generate 6 unit tests for find_id in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 54b055e9fb1ce053
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18759
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-fe366a99a6f7"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-fe366a99a6f7.txt

## Output excerpt

#[cfg(test)]
mod tests_find_id {
    use super::*;
    use crate::store::{KINDS, read_strict};
    use crate::StoreError;
    use indexmap::Map;
    use serde_json::Value;

    #[test]
    fn find_id_found_first_kind() {
        let id = "test-id-1";
        match find_id(id) {
            Ok(Some((found_kind, entry))) => {
                assert_eq!(found_kind, KINDS[0].0);
                assert_eq!(entry.get("id").and_then(|v| v.as_str()), Some(id));
            }
            Ok(None) => panic!("expected to find id"),
            Err(e) => panic!("unexpected error: {:?}", e),
        }
    }

    #[test]
    fn find_id_found_second_kind() {
        let id = "test-id-2";
        match find_id(id) {
            Ok(Some((found_kind, entry))) => {
                assert!(KINDS.iter().any(|(k, _)| k == &found_kind));
                assert_eq!(entry.get("id").and_then(|v| v.as_str()), Some(id));
            }
            Ok(None) => panic!("expected to find id"),
            Err(e) => panic!("unexpected error: {:?}", e),
        }
    }

    #[test]
    fn find_id_not_found() {
        let
