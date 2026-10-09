# Burn execution exec-b5b1ee21dd72

- ts: 2026-10-08T20:54:26Z
- lane: nvidia
- task_id: task-c330f0deea4e
- kind: testgen_rs (round 11)
- objective: generate 6 unit tests for strf in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: e2f6d543c7f31ee7
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 10533
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-b5b1ee21dd72"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-b5b1ee21dd72.txt

## Output excerpt

#[cfg(test)]
mod tests_strf {
    use super::strf;
    use serde_json::{Map, Value};

    #[test]
    fn test_strf_found() {
        let mut m = Map::new();
        m.insert("key".to_string(), Value::String("value".to_string()));
        assert_eq!(strf(&m, "key"), Some("value".to_string()));
    }

    #[test]
    fn test_strf_empty_string() {
        let mut m = Map::new();
        m.insert("key".to_string(), Value::String("".to_string()));
        assert_eq!(strf(&m, "key"), Some("".to_string()));
    }

    #[test]
    fn test_strf_unicode() {
        let mut m = Map::new();
        m.insert("key".to_string(), Value::String("🦀 rust 🚀".to_string()));
        assert_eq!(strf(&m, "key"), Some("🦀 rust 🚀".to_string()));
    }

    #[test]
    fn test_strf_missing_key() {
        let m: Map<String, Value> = Map::new();
        assert_eq!(strf(&m, "missing"), None);
    }

    #[test]
    fn test_strf_non_string_value() {
        let mut m = Map::new();
        m.insert("num".to_string(), Value::Number(42.into()));
        m.insert("bool".to_string(), Value::Bool(true));
        m.insert("null".to_string(), Value::Null);
        assert_eq!(strf(&m, "num"), None);
        assert_eq!(strf(&m, "bool"), None);
        assert_eq!(strf(&m, "null"), None);
    }

    #[test]
    fn test_strf_adversarial_large_key() {
        let big_key = "x".repeat(10_000);
        let mut m = Map::new();
        m.insert(big_key.clone(), Value::String("ok".to_string()));
        assert_eq!(strf(&m, &big_key), Some("ok".to_string()));
        let non_exist = "y".repeat(10_000);
        assert_eq!(strf(&m, &non_exist), None);
    }
}
