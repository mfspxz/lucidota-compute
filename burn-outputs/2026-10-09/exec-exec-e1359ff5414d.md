# Burn execution exec-e1359ff5414d

- ts: 2026-10-09T20:11:53Z
- lane: nvidia
- task_id: task-06ccfb3b37ff
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for strf in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 598bb7e7d2254419
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=no, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 12116
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-e1359ff5414d"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-e1359ff5414d.txt

## Output excerpt

#[cfg(test)]
mod tests_strf {
    use super::*;
    use serde_json::{Map, Value};

    #[test]
    fn strf_returns_some_for_string_value() {
        let mut m = Map::new();
        m.insert("key".to_string(), Value::String("value".to_string()));
        assert_eq!(strf(&m, "key"), Some("value".to_string()));
    }

    #[test]
    fn strf_returns_none_for_non_string_value() {
        let mut m = Map::new();
        m.insert("num".to_string(), Value::Number(serde_json::Number::from(42)));
        assert_eq!(strf(&m, "num"), None);
    }

    #[test]
    fn strf_returns_none_for_missing_key() {
        let m = Map::new();
        assert_eq!(strf(&m, "absent"), None);
    }

    #[test]
    fn strf_handles_empty_string_value() {
        let mut m = Map::new();
        m.insert("empty".to_string(), Value::String("".to_string()));
        assert_eq!(strf(&m, "empty"), Some("".to_string()));
    }

    #[test]
    fn strf_handles_unicode_string() {
        let mut m = Map::new();
        m.insert("unicode".to_string(), Value::String("🦀 rust 🚀".to_string()));
        assert_eq!(strf(&m, "unicode"), Some("🦀 rust 🚀".to_string()));
    }

    #[test]
    fn strf_adversarial_large_map_does_not_panic() {
        let mut m = Map::new();
        for i in 0..10_000 {
            m.insert(format!("key{}", i), Value::String(format!("val{}", i)));
        }
        m.insert("target".to_string(), Value::String("found".to_string()));
        assert_eq!(strf(&m, "target"), Some("found".to_string()));
    }
}
