# Burn execution exec-82c9d14a112d

- ts: 2026-10-08T20:21:01Z
- lane: nvidia
- task_id: task-ee16f4f85203
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for kv in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: f29703d6223fc475
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15874
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-82c9d14a112d"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-82c9d14a112d.txt

## Output excerpt

#[cfg(test)]
mod tests_kv {
    use super::kv;
    use std::collections::BTreeMap;

    #[test]
    fn test_kv_empty_input() {
        let args: Vec<String> = vec![];
        let map = kv(&args);
        assert!(map.is_empty());
    }

    #[test]
    fn test_kv_single_pair() {
        let args = vec!["key=value".to_string()];
        let map = kv(&args);
        assert_eq!(map.get("key"), Some(&"value".to_string()));
        assert_eq!(map.len(), 1);
    }

    #[test]
    fn test_kv_multiple_pairs_no_duplicates() {
        let args = vec!["a=1".to_string(), "b=2".to_string(), "c=3".to_string()];
        let map = kv(&args);
        assert_eq!(map.get("a"), Some(&"1".to_string()));
        assert_eq!(map.get("b"), Some(&"2".to_string()));
        assert_eq!(map.get("c"), Some(&"3".to_string()));
        assert_eq!(map.len(), 3);
    }

    #[test]
    fn test_kv_error_path_no_equals() {
        let args = vec!["novaule".to_string(), "also".to_string()];
        let map = kv(&args);
        assert!(map.is_empty());
    }

    #[test]
    fn test_kv_error_path_empty_key_or_value() {
        let args = vec!["=value".to_string(), "key=".to_string()];
        let map = kv(&args);
        assert_eq!(map.get(""), Some(&"value".to_string()));
        assert_eq!(map.get("key"), Some(&"".to_string()));
        assert_eq!(map.len(), 2);
    }

    #[test]
    fn test_kv_adversarial_hostile_input() {
        let long = "x".repeat(10_000);
        let args = vec![
            format!("unicode_😀={}", long),
            "a=b=c=d".to_string(),
            "normal=value".to_string(),
        ];
        let map = kv(&args);
        assert_eq!(map.get("unicode_😀"), Some(&long));
        assert_eq!(map.get("a"), Some(&"b=c=d".to_string()));
        assert_eq!(map.get("normal"), Some(&"value".to_string()));
        assert_eq!(map.len(), 3);
    }
}
