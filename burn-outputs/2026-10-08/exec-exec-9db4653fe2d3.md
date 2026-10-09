# Burn execution exec-9db4653fe2d3

- ts: 2026-10-08T20:28:38Z
- lane: nvidia
- task_id: task-f06c673fb07e
- kind: testgen_rs (round 3)
- objective: generate 6 unit tests for strf in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 418d104d9edff29f
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14293
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-9db4653fe2d3"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-9db4653fe2d3.txt

## Output excerpt

#[cfg(test)]
mod tests_strf {
    use super::*;
    use serde_json::Value;
    use std::collections::HashMap;

    #[test]
    fn strf_returns_some_when_key_present_string() {
        let mut m: HashMap<String, Value> = HashMap::new();
        m.insert("foo".to_string(), Value::String("bar".to_string()));
        assert_eq!(strf(&m, "foo"), Some("bar".to_string()));
    }

    #[test]
    fn strf_returns_some_even_for_empty_string() {
        let mut m: HashMap<String, Value> = HashMap::new();
        m.insert("empty".to_string(), Value::String("".to_string()));
        assert_eq!(strf(&m, "empty"), Some("".to_string()));
    }

    #[test]
    fn strf_returns_none_when_key_missing() {
        let m: HashMap<String, Value> = HashMap::new();
        assert_eq!(strf(&m, "missing"), None);
    }

    #[test]
    fn strf_returns_none_when_value_is_not_string() {
        let mut m: HashMap<String, Value> = HashMap::new();
        m.insert("num".to_string(), Value::Number(42.into()));
        assert_eq!(strf(&m, "num"), None);
    }

    #[test]
    fn strf_returns_none_when_value_is_null() {
        let mut m: HashMap<String, Value> = HashMap::new();
        m.insert("null".to_string(), Value::Null);
        assert_eq!(strf(&m, "null"), None);
    }

    #[test]
    fn strf_adversarial_long_and_unicode_key() {
        let big = "🦀".repeat(5000);
        let mut m: HashMap<String, Value> = HashMap::new();
        let key = "  key⚡with💩unicode  ";
        m.insert(key.to_string(), Value::String(big.clone()));
        assert_eq!(strf(&m, key), Some(big));
    }
}
