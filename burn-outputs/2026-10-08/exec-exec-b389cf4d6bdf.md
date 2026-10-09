# Burn execution exec-b389cf4d6bdf

- ts: 2026-10-08T20:20:57Z
- lane: nvidia
- task_id: task-3978df0678b1
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for strf in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 8d48c64099de1830
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 9814
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-b389cf4d6bdf"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-b389cf4d6bdf.txt

## Output excerpt

#[cfg(test)]
mod tests_strf {
    use super::*;
    use serde_json::{json, Map, Value};

    #[test]
    fn strf_returns_string_when_key_present() {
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
        m.insert("num".to_string(), json!(42));
        assert_eq!(strf(&m, "num"), "");
    }

    #[test]
    fn strf_returns_empty_when_value_is_null() {
        let mut m = Map::new();
        m.insert("null".to_string(), Value::Null);
        assert_eq!(strf(&m, "null"), "");
    }

    #[test]
    fn strf_handles_empty_string_value() {
        let mut m = Map::new();
        m.insert("empty".to_string(), json!(""));
        assert_eq!(strf(&m, "empty"), "");
    }

    #[test]
    fn strf_adversarial_unicode_and_long() {
        let long = "🦀".repeat(10_000);
        let mut m = Map::new();
        m.insert("unicode".to_string(), json!(long.clone()));
        assert_eq!(strf(&m, "unicode"), long);
        m.insert("obj".to_string(), json!({ "a": 1 }));
        assert_eq!(strf(&m, "obj"), "");
    }
}
