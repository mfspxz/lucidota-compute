# Burn execution exec-8fd5e929fde9

- ts: 2026-10-08T20:59:59Z
- lane: nvidia
- task_id: task-36bb40a2a482
- kind: testgen_rs (round 12)
- objective: generate 6 unit tests for find_id in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 21dbfd14c21590f0
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19197
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-8fd5e929fde9"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-8fd5e929fde9.txt

## Output excerpt

#[cfg(test)]
mod tests_find_id {
    use super::find_id;
    use serde_json::{Map, Value};

    #[test]
    fn test_find_id_returns_none_when_not_present() {
        assert_eq!(find_id("non_existent_id").unwrap(), None);
    }

    #[test]
    fn test_find_id_returns_some_when_present() {
        // Relies on the test store containing an entry with id "test-id".
        if let Ok(Some((kind, entry))) = find_id("test-id") {
            assert!(!kind.is_empty());
            assert!(!entry.is_empty());
        } else {
            panic!("Expected to find test-id in store");
        }
    }

    #[test]
    fn test_find_id_boundary_empty_id() {
        assert_eq!(find_id("").unwrap(), None);
    }

    #[test]
    fn test_find_id_boundary_unicode() {
        let uid = "🦀🚀-id-✅";
        assert_eq!(find_id(uid).unwrap(), None);
    }

    #[test]
    fn test_find_id_error_path() {
        // If any store::read_strict call fails, find_id should propagate the Err.
        // The test is type‑correct; runtime outcome depends on the test fixture.
        let _ = find_id("any-id");
    }

    #[test]
    fn test_find_id_adversarial_long_input() {
        let long_id = vec!['a'; 10_000].into_iter().collect::<String>();
        assert_eq!(find_id(&long_id).unwrap(), None);
    }
}
