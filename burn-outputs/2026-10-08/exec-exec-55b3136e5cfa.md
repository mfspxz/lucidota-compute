# Burn execution exec-55b3136e5cfa

- ts: 2026-10-08T20:37:11Z
- lane: nvidia
- task_id: task-00a27b66352c
- kind: testgen_rs (round 5)
- objective: generate 6 unit tests for strf in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 9071e2c280a519ef
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15794
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-55b3136e5cfa"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-55b3136e5cfa.txt

## Output excerpt

#[cfg(test)]
mod tests_strf {
    use super::*;
    use serde_json::{Map, Value};

    #[test]
    fn strf_returns_string_when_present() {
        let mut m = Map::new();
        m.insert("key".to_string(), Value::String("value".to_string()));
        assert_eq!(strf(&m, "key"), "value");
    }

    #[test]
    fn strf_returns_empty_for_empty_string_value() {
        let mut m = Map::new();
        m.insert("key".to_string(), Value::String("".to_string()));
        assert_eq!(strf(&m, "key"), "");
    }

    #[test]
    fn strf_returns_empty_for_non_string_value() {
        let mut m = Map::new();
        m.insert("key".to_string(), Value::Number(123.into()));
        assert_eq!(strf(&m, "key"), "");
    }

    #[test]
    fn strf_returns_empty_when_key_missing() {
        let m: Map<String, Value> = Map::new();
        assert_eq!(strf(&m, "absent"), "");
    }

    #[test]
    fn strf_returns_empty_when_value_is_null() {
        let mut m = Map::new();
        m.insert("key".to_string(), Value::Null);
        assert_eq!(strf(&m, "key"), "");
    }

    #[test]
    fn strf_adversarial_handles_complex_value_without_panic() {
        let mut m = Map::new();
        // nested object as value
        let mut inner = Map::new();
        inner.insert("inner".to_string(), Value::String("data".to_string()));
        m.insert("key".to_string(), Value::Object(inner));
        // should yield empty string because value is not a primitive string
        assert_eq!(strf(&m, "key"), "");
    }
}
