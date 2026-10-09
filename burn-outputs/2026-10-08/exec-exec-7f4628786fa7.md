# Burn execution exec-7f4628786fa7

- ts: 2026-10-08T20:30:45Z
- lane: nvidia
- task_id: task-563c887f7dde
- kind: testgen_rs (round 3)
- objective: generate 6 unit tests for reject_unknown in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 2244a9347e9301cd
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 12876
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-7f4628786fa7"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-7f4628786fa7.txt

## Output excerpt

#[cfg(test)]
mod tests_reject_unknown {
    use super::*;
    use std::collections::BTreeMap;

    #[test]
    fn test_empty_input_ok() {
        let kv: BTreeMap<String, String> = BTreeMap::new();
        let known: &[&str] = &[];
        assert_eq!(reject_unknown(&kv, known), Ok(()));
    }

    #[test]
    fn test_known_only_ok() {
        let mut kv = BTreeMap::new();
        kv.insert("id".to_string(), "1".to_string());
        kv.insert("statement".to_string(), "stmt".to_string());
        let known = &["id", "statement"];
        assert_eq!(reject_unknown(&kv, known), Ok(()));
    }

    #[test]
    fn test_boundary_known_slice_empty_but_kv_has_keys_err() {
        let mut kv = BTreeMap::new();
        kv.insert("id".to_string(), "1".to_string());
        let known: &[&str] = &[];
        assert_eq!(reject_unknown(&kv, known), Err(ExitCode::from(2)));
    }

    #[test]
    fn test_single_unknown_err() {
        let mut kv = BTreeMap::new();
        kv.insert("id".to_string(), "1".to_string());
        kv.insert("foo".to_string(), "bar".to_string());
        let known = &["id"];
        assert_eq!(reject_unknown(&kv, known), Err(ExitCode::from(2)));
    }

    #[test]
    fn test_multiple_unknown_err() {
        let mut kv = BTreeMap::new();
        kv.insert("a".to_string(), "1".to_string());
        kv.insert("b".to_string(), "2".to_string());
        kv.insert("c".to_string(), "3".to_string());
        let known = &["a"];
        assert_eq!(reject_unknown(&kv, known), Err(ExitCode::from(2)));
    }

    #[test]
    fn test_adversarial_homoglyph_keys() {
        let mut kv = BTreeMap::new();
        kv.insert(format!("i\u{200D}d"), "value".to_string());
        let known = &["id"];
        assert_eq!(reject_unknown(&kv, known), Err(ExitCode::from(2)));
    }
}
