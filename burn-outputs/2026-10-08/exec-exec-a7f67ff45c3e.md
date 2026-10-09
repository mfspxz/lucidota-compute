# Burn execution exec-a7f67ff45c3e

- ts: 2026-10-08T20:32:45Z
- lane: nvidia
- task_id: task-64f389fc7b67
- kind: testgen_rs (round 4)
- objective: generate 6 unit tests for kv in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: fbbe878a8c05ec28
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14486
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-a7f67ff45c3e"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-a7f67ff45c3e.txt

## Output excerpt

#[cfg(test)]
mod tests_kv {
    use super::*;
    use std::collections::BTreeMap;

    #[test]
    fn test_kv_empty() {
        let args: Vec<String> = vec![];
        let map = kv(&args);
        assert!(map.is_empty());
    }

    #[test]
    fn test_kv_simple_pair() {
        let args = vec!["key=value".to_string()];
        let map = kv(&args);
        assert_eq!(map.get("key"), Some(&"value".to_string()));
        assert_eq!(map.len(), 1);
    }

    #[test]
    fn test_kv_multiple_pairs_and_ignored() {
        let args = vec![
            "a=1".to_string(),
            "b".to_string(),
            "c=3".to_string(),
            "d=".to_string(),
        ];
        let map = kv(&args);
        assert_eq!(map.len(), 3);
        assert_eq!(map.get("a"), Some(&"1".to_string()));
        assert_eq!(map.get("c"), Some(&"3".to_string()));
        assert_eq!(map.get("d"), Some(&"".to_string()));
    }

    #[test]
    fn test_kv_overwrite_last_wins() {
        let args = vec!["x=first".to_string(), "x=second".to_string()];
        let map = kv(&args);
        assert_eq!(map.get("x"), Some(&"second".to_string()));
        assert_eq!(map.len(), 1);
    }

    #[test]
    fn test_kv_special_characters() {
        let args = vec![r#"key with spaces=value with = inside"#.to_string()];
        let map = kv(&args);
        assert_eq!(
            map.get("key with spaces"),
            Some(&"value with = inside".to_string())
        );
    }

    #[test]
    fn test_kv_adversarial_long_input() {
        let big = "x".repeat(10_000);
        let args = vec![format!("{}={}", big, big)];
        let map = kv(&args);
        assert_eq!(map.len(), 1);
        assert_eq!(map.get(&big), Some(&big));
    }
}
