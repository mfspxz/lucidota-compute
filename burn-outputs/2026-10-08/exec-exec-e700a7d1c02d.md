# Burn execution exec-e700a7d1c02d

- ts: 2026-10-08T20:34:06Z
- lane: nvidia
- task_id: task-d33d247175b0
- kind: testgen_rs (round 4)
- objective: generate 6 unit tests for reject_unknown in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: c2cba46d1ddcffd8
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 20458
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-e700a7d1c02d"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-e700a7d1c02d.txt

## Output excerpt

```rust
#[cfg(test)]
mod tests_reject_unknown {
    use super::*;
    use std::collections::BTreeMap;

    #[test]
    fn reject_unknown_empty_input_is_ok() {
        let kv: BTreeMap<String, String> = BTreeMap::new();
        let known: &[&str] = &[];
        assert_eq!(reject_unknown(&kv, known), Ok(()));
    }

    #[test]
    fn reject_unknown_only_known_keys_is_ok() {
        let mut kv = BTreeMap::new();
        kv.insert("id".to_string(), "1".to_string());
        kv.insert("statement".to_string(), "S".to_string());
        let known = &["id", "statement"];
        assert_eq!(reject_unknown(&kv, known), Ok(()));
    }

    #[test]
    fn reject_unknown_boundary_known_slice_empty_but_kv_has_one_known() {
        let mut kv = BTreeMap::new();
        kv.insert("foo".to_string(), "bar".to_string());
        let known: &[&str] = &[];
        assert_eq!(reject_unknown(&kv, known), Err(ExitCode::from(2)));
    }

    #[test]
    fn reject_unknown_single_unknown_key() {
        let mut kv = BTreeMap::new();
        kv.insert("id".to_string(), "1".to_string());
        kv.insert("extra".to_string(), "x".to_string());
        let known = &["id"];
        assert_eq!(reject_unknown(&kv, known), Err(ExitCode::from(2)));
    }

    #[test]
    fn reject_unknown_multiple_unknown_keys() {
        let mut kv = BTreeMap::new();
        kv.insert("a".to_string(), "1".to_string());
        kv.insert("b".to_string(), "2".to_string());
        kv.insert("c".to_string(), "3".to_string());
        let known = &["a"];
        assert_eq!(reject_unknown(&kv, known), Err(ExitCode::from(2)));
    }

    #[test]
    fn reject_unknown_adversarial_whitespace_and_unicode() {
        let mut kv = BTreeMap::new();
        kv.insert("id".to_string(), "1".to_string());
        kv.insert("id\u{200D}".to_string(), "tampered".to_string()); // zero‑width joiner
        kv.insert(" id".to_string(), "also".to_string()); // leading space
        let known = &["id"];
        assert_eq!(reject_unknown(&kv, known), Err(ExitCode::from(2)));
    }
}
```
