# Burn execution exec-0e036c5e1cad

- ts: 2026-10-09T04:43:26Z
- lane: nvidia
- task_id: task-cf8d4c281111
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for strf in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 683576215d25a457
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=no, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15030
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-0e036c5e1cad"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-0e036c5e1cad.txt

## Output excerpt

#[cfg(test)]
mod tests_strf {
    use super::*;
    use serde_json::{Map, Value};

    #[test]
    fn test_strf_returns_some_for_string() {
        let mut m: Map<String, Value> = Map::new();
        m.insert("key".to_string(), Value::String("value".to_string()));
        assert_eq!(strf(&m, "key"), Some("value".to_string()));
    }

    #[test]
    fn test_strf_returns_some_for_empty_string() {
        let mut m: Map<String, Value> = Map::new();
        m.insert("key".to_string(), Value::String("".to_string()));
        assert_eq!(strf(&m, "key"), Some("".to_string()));
    }

    #[test]
    fn test_strf_returns_none_for_missing_key() {
        let m: Map<String, Value> = Map::new();
        assert_eq!(strf(&m, "missing"), None);
    }

    #[test]
    fn test_strf_returns_none_for_number_value() {
        let mut m: Map<String, Value> = Map::new();
        m.insert("key".to_string(), Value::Number(42.into()));
        assert_eq!(strf(&m, "key"), None);
    }

    #[test]
    fn test_strf_returns_none_for_null_value() {
        let mut m: Map<String, Value> = Map::new();
        m.insert("key".to_string(), Value::Null);
        assert_eq!(strf(&m, "key"), None);
    }

    #[test]
    fn test_strf_adversarial_large_key_and_unicode() {
        let big_key = "k".repeat(10_000);
        let unicode_val = "🦀🚀💥";
        let mut m: Map<String, Value> = Map::new();
        m.insert(big_key.clone(), Value::String(unicode_val.to_string()));
        assert_eq!(strf(&m, &big_key), Some(unicode_val.to_string()));
        let fake_key = "x".repeat(10_000);
        assert_eq!(strf(&m, &fake_key), None);
    }
}
