# Burn execution exec-0a6fcecf17fc

- ts: 2026-10-08T20:56:51Z
- lane: nvidia
- task_id: task-f3e90579a5b2
- kind: testgen_rs (round 11)
- objective: generate 6 unit tests for reject_unknown in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 9142085df6e264b4
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 21312
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-0a6fcecf17fc"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-0a6fcecf17fc.txt

## Output excerpt

#[cfg(test)]
mod tests_reject_unknown {
    use super::{reject_unknown, ExitCode};
    use std::collections::BTreeMap;

    #[test]
    fn test_empty_input() {
        let kv = BTreeMap::new();
        let known: &[&str] = &[];
        assert!(reject_unknown(&kv, known).is_ok());
    }

    #[test]
    fn test_only_known_keys() {
        let mut kv = BTreeMap::new();
        kv.insert("id".to_string(), "1".to_string());
        kv.insert("statement".to_string(), "s".to_string());
        let known = &["id", "statement"];
        assert!(reject_unknown(&kv, known).is_ok());
    }

    #[test]
    fn test_known_list_with_duplicates() {
        let mut kv = BTreeMap::new();
        kv.insert("id".to_string(), "1".to_string());
        let known = &["id", "id"];
        assert!(reject_unknown(&kv, known).is_ok());
    }

    #[test]
    fn test_single_unknown_key() {
        let mut kv = BTreeMap::new();
        kv.insert("foo".to_string(), "bar".to_string());
        let known = &["id"];
        assert_eq!(reject_unknown(&kv, known), Err(ExitCode::from(2)));
    }

    #[test]
    fn test_multiple_unknown_keys() {
        let mut kv = BTreeMap::new();
        kv.insert("foo".to_string(), "1".to_string());
        kv.insert("bar".to_string(), "2".to_string());
        let known = &["id"];
        assert_eq!(reject_unknown(&kv, known), Err(ExitCode::from(2)));
    }

    #[test]
    fn test_adversarial_unicode_homoglyph() {
        // Cyrillic small letter 'а' (U+0430) visually identical to Latin 'a'
        let mut kv = BTreeMap::new();
        let key = "\u{0430}d".to_string(); // "аd"
        kv.insert(key, "value".to_string());
        let known = &["id"];
        assert_eq!(reject_unknown(&kv, known), Err(ExitCode::from(2)));
    }
}
