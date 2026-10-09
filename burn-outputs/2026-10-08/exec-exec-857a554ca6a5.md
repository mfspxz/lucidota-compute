# Burn execution exec-857a554ca6a5

- ts: 2026-10-08T20:13:37Z
- lane: nvidia
- task_id: task-4d6cd66ba424
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for reject_unknown in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 3fe39efa68b4096a
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 24946
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-857a554ca6a5"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-857a554ca6a5.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_reject_unknown {
    use super::*;
    use std::collections::BTreeMap;

    #[test]
    fn test_empty_kv_and_known() {
        let kv: BTreeMap<String, String> = BTreeMap::new();
        let known: &[&str] = &[];
        assert_eq!(reject_unknown(&kv, known), Ok(()));
    }

    #[test]
    fn test_only_known_keys_present() {
        let mut kv = BTreeMap::new();
        kv.insert("id".to_string(), "42".to_string());
        kv.insert("statement".to_string(), "hello".to_string());
        let known = &["id", "statement"];
        assert_eq!(reject_unknown(&kv, known), Ok(()));
    }

    #[test]
    fn test_known_superset_allows_missing_known() {
        let mut kv = BTreeMap::new();
        kv.insert("scope".to_string(), "global".to_string());
        let known = &["scope", "authority", "enforcement_point"]; // extra known keys not in kv
        assert_eq!(reject_unknown(&kv, known), Ok(()));
    }

    #[test]
    fn test_single_unknown_returns_error() {
        let mut kv = BTreeMap::new();
        kv.insert("bad_key".to_string(), "value".to_string());
        let known = &["id"];
        assert_eq!(reject_unknown(&kv, known), Err(ExitCode::from(2)));
    }

    #[test]
    fn test_multiple_unknowns_returns_error() {
        let mut kv = BTreeMap::new();
        kv.insert("foo".to_string(), "1".to_string());
        kv.insert("bar".to_string(), "2".to_string());
        kv.insert("baz".to_string(), "3".to_string());
        let known = &["qux"];
        assert_eq!(reject_unknown(&kv, known), Err(ExitCode::from(2)));
    }

    #[test]
    fn test_adversarial_empty_key_handling() {
        // Hostile caller supplies known list containing an empty string;
        // kv also contains an empty‑string key – should be accepted.
        let mut kv = BTreeMap::new();
        kv.insert("".to_string(), "empty‑key value".to_string());
        let known = &[""]; // known includes the empty string
        assert_eq!(reject_unknown(&kv, known), Ok(()));
    }
}
```
