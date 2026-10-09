# Burn execution exec-9b9248bec2ee

- ts: 2026-10-08T20:27:25Z
- lane: nvidia
- task_id: task-bea2aff9abb9
- kind: testgen_rs (round 2)
- objective: generate 6 unit tests for strf in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 6e00e55299fe0e40
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 11879
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-9b9248bec2ee"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-9b9248bec2ee.txt

## Output excerpt

#[cfg(test)]
mod tests_strf {
    use super::*;
    use serde_json::{json, Map, Value};

    #[test]
    fn strf_returns_string_when_present() {
        let mut m = Map::new();
        m.insert("name".to_string(), json!("Alice"));
        assert_eq!(strf(&m, "name"), "Alice");
    }

    #[test]
    fn strf_returns_empty_when_key_missing() {
        let m = Map::new();
        assert_eq!(strf(&m, "foo"), "");
    }

    #[test]
    fn strf_returns_empty_when_value_not_string() {
        let mut m = Map::new();
        m.insert("age".to_string(), json!(42));
        assert_eq!(strf(&m, "age"), "");
    }

    #[test]
    fn strf_returns_empty_when_value_is_null() {
        let mut m = Map::new();
        m.insert("null".to_string(), Value::Null);
        assert_eq!(strf(&m, "null"), "");
    }

    #[test]
    fn strf_returns_empty_when_value_is_array() {
        let mut m = Map::new();
        m.insert("list".to_string(), json!([1,2,3]));
        assert_eq!(strf(&m, "list"), "");
    }

    #[test]
    fn strf_handles_hostile_key_with_unicode_and_spaces() {
        let mut m = Map::new();
        let key = "😀🚀 key with spaces and emojis 😀";
        m.insert(key.to_string(), json!("value"));
        assert_eq!(strf(&m, key), "value");
        let wrong = "😀🚀 key with spaces and emojis 😁";
        assert_eq!(strf(&m, wrong), "");
    }
}
