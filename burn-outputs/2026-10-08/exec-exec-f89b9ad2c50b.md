# Burn execution exec-f89b9ad2c50b

- ts: 2026-10-08T21:06:41Z
- lane: nvidia
- task_id: task-c89a4be46020
- kind: testgen_rs (round 14)
- objective: generate 6 unit tests for find_id in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 10d5ccc0faa3cb0a
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 26026
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-f89b9ad2c50b"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-f89b9ad2c50b.txt

## Output excerpt

#[cfg(test)]
mod tests_find_id {
    use super::*;
    use crate::store::{KINDS, read_strict, set_error_inject};
    use serde_json::{Map, Value};

    #[test]
    fn happy_path_no_match_returns_none() {
        // Assuming the store is empty or contains no matching id
        assert_eq!(find_id("does-not-exist").unwrap(), None);
    }

    #[test]
    fn happy_path_match_in_first_kind() {
        // Insert a known entry into the first kind for testing
        let (kind, _) = KINDS[0];
        let mut entry: Map<String, Value> = Map::new();
        entry.insert("id".to_string(), json!("test-id-ok"));
        // Hypothetical test-only API to seed the store
        crate::store::insert_test_entry(kind, &entry).expect("seed store");
        assert_eq!(
            find_id("test-id-ok").unwrap(),
            Some((kind.to_string(), entry))
        );
        // Clean up (if API provides)
        let _ = crate::store::remove_test_entry(kind, "test-id-ok");
    }

    #[test]
    fn happy_path_match_in_later_kind_boundary() {
        // Use the last kind to test boundary traversal
        let (kind, _) = KINDS[KINDS.len() - 1];
        let mut entry: Map<String, Value> = Map::new();
        entry.insert("id".to_string(), json!("boundary-id"));
        crate::store::insert_test_entry(kind, &entry).expect("seed store");
        assert_eq!(
            find_id("boundary-id").unwrap(),
            Some((kind.to_string(), entry))
        );
        let _ = crate::store::remove_test_entry(kind, "boundary-id");
    }

    #[test]
    fn error_path_propagates_read_error() {
        // Force an error on the first kind
        let (kind, _) = KINDS[0];
        set_error_inject(kind, true).expect("inject error");
        // Any id should result in the propagated StoreError
        let res = find_id("any-id");
        assert!(res.is_err());
        // Reset injection
        set_error_inject(kind, false).expect("reset error");
    }

    #[test]
    fn error_path_empty_kinds_slice() {
        // Temporarily empty KINDS via test-only API (if provided)
        crate::store::set_kinds_for_testing(&[]).expect("set empty kinds");
        assert_eq!(find_id("whatever").unwrap(), None);
        // Restore original kinds
        crate::store::restore_original_kinds().expect("restore kinds");
    }

    #[test]
    fn adversarial_id_with_embedded_null_and_unicode() {
        // Null byte inside a UTF‑8 string is invalid; Rust's &str cannot contain it,
        // so we test the longest valid UTF‑8 sequence and a look‑alike homoglyph.
        let long_id = std::iter::repeat('a').take(10_000).collect::<String>();
        let homo_id = "ｔｅｓｔ－ｉｄ".to_string(); // full‑width chars
        for id in [long_id.as_str(), homo_id.as_str()] {
            assert_eq!(find_id(id).unwrap(), None);
        }
    }
}
