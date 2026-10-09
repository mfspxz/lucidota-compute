# Burn execution exec-2fda768a7475

- ts: 2026-10-08T20:27:31Z
- lane: nvidia
- task_id: task-6596728938ca
- kind: testgen_rs (round 2)
- objective: generate 6 unit tests for kv in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 54c700ffe41cfc19
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 18814
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-2fda768a7475"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-2fda768a7475.txt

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
    fn test_kv_duplicate_keys_last_wins() {
        let args = vec![
            "a=first".to_string(),
            "a=second".to_string(),
            "b=only".to_string(),
        ];
        let map = kv(&args);
        assert_eq!(map.get("a"), Some(&"second".to_string()));
        assert_eq!(map.get("b"), Some(&"only".to_string()));
        assert_eq!(map.len(), 2);
    }

    #[test]
    fn test_reject_unknown_err_one() {
        let kv = BTreeMap::from([("foo".to_string(), "bar".to_string())]);
        let known = &["id", "statement"];
        assert_eq!(super::reject_unknown(&kv, known), Err(super::ExitCode::from(2)));
    }

    #[test]
    fn test_reject_unknown_err_two() {
        let kv = BTreeMap::from([
            "id".to_string() => "1".to_string(),
            "extra".to_string() => "val".to_string(),
            "another".to_string() => "x".to_string(),
        ]);
        let known = &["id", "statement", "text"];
        assert_eq!(super::reject_unknown(&kv, known), Err(super::ExitCode::from(2)));
    }

    #[test]
    fn test_kv_adversarial_input() {
        let huge = "x".repeat(10_000);
        let args = vec![
            "=".to_string(),
            "===".to_string(),
            format!("unicode={}", "🚀💩✅".to_string()),
            format!("big={}", huge),
            "normal=ok".to_string(),
            "weird=\x00\x01\x02".to_string(),
        ];
        let map = kv(&args);
        assert_eq!(map.get(""), Some(&"==".to_string()));
        assert_eq!(map.get("unicode"), Some(&"🚀💩✅".to_string()));
        assert_eq!(map.get("big"), Some(&huge));
        assert_eq!(map.get("normal"), Some(&"ok".to_string()));
        assert_eq!(map.get("weird"), Some(&"\x00\x01\x02".to_string()));
        assert!(!map.contains_key("nosign"));
    }
}
