# Burn execution exec-a160f16ac76d

- ts: 2026-10-08T20:14:28Z
- lane: nvidia
- task_id: task-7711640194a1
- kind: testgen_rs (round 1)
- objective: generate 6 unit tests for strf in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 6f2e6022b3547237
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 10894
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-a160f16ac76d"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-a160f16ac76d.txt

## Output excerpt

#[cfg(test)]
mod tests_strf {
    use super::strf;
    use serde_json::{Map, Value};

    #[test]
    fn strf_returns_some_when_string_present() {
        let mut m = Map::new();
        m.insert("key".to_string(), Value::String("value".to_string()));
        assert_eq!(strf(&m, "key"), Some("value".to_string()));
    }

    #[test]
    fn strf_returns_some_for_empty_string() {
        let mut m = Map::new();
        m.insert("key".to_string(), Value::String("".to_string()));
        assert_eq!(strf(&m, "key"), Some("".to_string()));
    }

    #[test]
    fn strf_returns_none_when_key_missing() {
        let m: Map<String, Value> = Map::new();
        assert_eq!(strf(&m, "key"), None);
    }

    #[test]
    fn strf_returns_none_when_value_is_not_string() {
        let mut m = Map::new();
        m.insert("key".to_string(), Value::Number(42.into()));
        assert_eq!(strf(&m, "key"), None);
    }

    #[test]
    fn strf_returns_none_when_value_is_null() {
        let mut m = Map::new();
        m.insert("key".to_string(), Value::Null);
        assert_eq!(strf(&m, "key"), None);
    }

    #[test]
    fn strf_handles_large_string_without_panic() {
        let big = "x".repeat(10_000_000); // 10 MB
        let mut m = Map::new();
        m.insert("big".to_string(), Value::String(big.clone()));
        assert_eq!(strf(&m, "big"), Some(big));
    }
}
