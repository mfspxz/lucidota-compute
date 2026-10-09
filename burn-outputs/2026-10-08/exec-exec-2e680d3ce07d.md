# Burn execution exec-2e680d3ce07d

- ts: 2026-10-08T21:14:15Z
- lane: nvidia
- task_id: task-5f983864dade
- kind: testgen_rs (round 17)
- objective: generate 6 unit tests for strf in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 15fea5455760799c
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=no, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 19094
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-2e680d3ce07d"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-2e680d3ce07d.txt

## Output excerpt

#[cfg(test)]
mod tests_strf {
    use super::*;
    use serde_json::{Map, Value};

    #[test]
    fn strf_returns_some_when_key_present_string() {
        let mut m = Map::new();
        m.insert("foo".to_string(), Value::String("bar".to_string()));
        assert_eq!(strf(&m, "foo"), Some("bar".to_string()));
    }

    #[test]
    fn strf_returns_some_empty_string_when_value_empty() {
        let mut m = Map::new();
        m.insert("foo".to_string(), Value::String("".to_string()));
        assert_eq!(strf(&m, "foo"), Some("".to_string()));
    }

    #[test]
    fn strf_returns_none_when_key_missing() {
        let mut m = Map::new();
        m.insert("other".to_string(), Value::String("baz".to_string()));
        assert_eq!(strf(&m, "missing"), None);
    }

    #[test]
    fn strf_returns_none_when_value_is_not_string() {
        let mut m = Map::new();
        m.insert("num".to_string(), Value::Number(42.into()));
        assert_eq!(strf(&m, "num"), None);
    }

    #[test]
    fn strf_returns_none_when_value_is_null() {
        let mut m = Map::new();
        m.insert("null".to_string(), Value::Null);
        assert_eq!(strf(&m, "null"), None);
    }

    #[test]
    fn strf_adversarial_huge_key_and_value() {
        let big_key = "x".repeat(10_000);
        let big_val = "🚀".repeat(5_000);
        let mut m = Map::new();
        m.insert(big_key.clone(), Value::String(big_val.clone()));
        assert_eq!(strf(&m, &big_key), Some(big_val));
    }
}
