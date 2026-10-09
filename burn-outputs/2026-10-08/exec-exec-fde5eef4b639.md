# Burn execution exec-fde5eef4b639

- ts: 2026-10-08T20:38:20Z
- lane: nvidia
- task_id: task-b8cdfe63ddb6
- kind: testgen_rs (round 6)
- objective: generate 6 unit tests for strf in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 6442fa2dd94e84f7
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14451
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-fde5eef4b639"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-fde5eef4b639.txt

## Output excerpt

#[cfg(test)]
mod tests_strf {
    use super::super::audit::strf;
    use serde_json::{Map, Value};

    #[test]
    fn strf_returns_some_for_string() {
        let mut m = Map::new();
        m.insert("foo".to_string(), Value::String("bar".to_string()));
        assert_eq!(strf(&m, "foo"), Some("bar".to_string()));
    }

    #[test]
    fn strf_returns_some_for_empty_string() {
        let mut m = Map::new();
        m.insert("empty".to_string(), Value::String("".to_string()));
        assert_eq!(strf(&m, "empty"), Some("".to_string()));
    }

    #[test]
    fn strf_returns_none_when_key_missing() {
        let mut m = Map::new();
        m.insert("other".to_string(), Value::String("value".to_string()));
        assert_eq!(strf(&m, "missing"), None);
    }

    #[test]
    fn strf_returns_none_for_non_string_value() {
        let mut m = Map::new();
        m.insert("num".to_string(), Value::Number(42.into()));
        assert_eq!(strf(&m, "num"), None);
    }

    #[test]
    fn strf_returns_none_for_null_value() {
        let mut m = Map::new();
        m.insert("null".to_string(), Value::Null);
        assert_eq!(strf(&m, "null"), None);
    }

    #[test]
    fn strf_adversarial_large_map_and_lookup() {
        let mut m = Map::new();
        for i in 0..10_000usize {
            m.insert(format!("key{}", i), Value::String(format!("val{}", i)));
        }
        assert_eq!(strf(&m, "key5000"), Some("val5000".to_string()));
        assert_eq!(strf(&m, "nosuch"), None);
        // lookup with a very long key
        let long_key = "k".repeat(1_000);
        assert_eq!(strf(&m, &long_key), None);
    }
}
