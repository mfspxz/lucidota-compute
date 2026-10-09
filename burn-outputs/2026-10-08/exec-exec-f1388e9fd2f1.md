# Burn execution exec-f1388e9fd2f1

- ts: 2026-10-08T21:06:36Z
- lane: nvidia
- task_id: task-6eeb7ad00dd8
- kind: testgen_rs (round 14)
- objective: generate 6 unit tests for strf in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: fa9c40815148cc72
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 23322
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-f1388e9fd2f1"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-f1388e9fd2f1.txt

## Output excerpt

#[cfg(test)]
mod tests_strf {
    use serde_json::{Map, Value};
    use super::strf;

    #[test]
    fn strf_returns_string_when_present() {
        let mut m = Map::new();
        m.insert("k".to_string(), Value::String("hello".to_string()));
        assert_eq!(strf(&m, "k"), "hello");
    }

    #[test]
    fn strf_returns_empty_when_key_missing() {
        let m = Map::new();
        assert_eq!(strf(&m, "k"), "");
    }

    #[test]
    fn strf_returns_empty_when_value_not_string() {
        let mut m = Map::new();
        m.insert("k".to_string(), Value::Number(42.into()));
        assert_eq!(strf(&m, "k"), "");
    }

    #[test]
    fn strf_returns_empty_string_value() {
        let mut m = Map::new();
        m.insert("k".to_string(), Value::String("".to_string()));
        assert_eq!(strf(&m, "k"), "");
    }

    #[test]
    fn strf_preserves_whitespace() {
        let mut m = Map::new();
        m.insert("k".to_string(), Value::String("  \t\n".to_string()));
        assert_eq!(strf(&m, "k"), "  \t\n");
    }

    #[test]
    fn strf_handles_long_key() {
        let long_key = "x".repeat(1_000_000);
        let mut m = Map::new();
        m.insert(long_key.clone(), Value::String("value".to_string()));
        assert_eq!(strf(&m, &long_key), "value");
        assert_eq!(strf(&m, &"y".repeat(1_000_000)), "");
    }
}
