# Burn execution exec-dfa7578a7b12

- ts: 2026-10-08T20:25:27Z
- lane: nvidia
- task_id: task-335c71cc6220
- kind: testgen_rs (round 2)
- objective: generate 6 unit tests for strf in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: dd01bddf4313f8d4
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 16691
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-dfa7578a7b12"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-dfa7578a7b12.txt

## Output excerpt

#[cfg(test)]
mod tests_strf {
    use super::*;
    use std::collections::HashMap;

    #[test]
    fn strf_returns_some_when_key_present_string() {
        let mut m: Map<String, Value> = HashMap::new();
        m.insert("foo".to_string(), Value::String("bar".to_string()));
        assert_eq!(strf(&m, "foo"), Some("bar".to_string()));
    }

    #[test]
    fn strf_returns_none_when_key_missing() {
        let m: Map<String, Value> = HashMap::new();
        assert_eq!(strf(&m, "foo"), None);
    }

    #[test]
    fn strf_returns_none_when_value_not_string() {
        let mut m: Map<String, Value> = HashMap::new();
        m.insert("num".to_string(), Value::Number(42.into()));
        assert_eq!(strf(&m, "num"), None);
        m.insert("bool".to_string(), Value::Bool(true));
        assert_eq!(strf(&m, "bool"), None);
        m.insert("null".to_string(), Value::Null);
        assert_eq!(strf(&m, "null"), None);
        m.insert("obj".to_string(), Value::Object(HashMap::new()));
        assert_eq!(strf(&m, "obj"), None);
        m.insert("arr".to_string(), Value::Vec(vec![]));
        assert_eq!(strf(&m, "arr"), None);
    }

    #[test]
    fn strf_boundary_empty_string() {
        let mut m: Map<String, Value> = HashMap::new();
        m.insert("empty".to_string(), Value::String("".to_string()));
        assert_eq!(strf(&m, "empty"), Some("".to_string()));
    }

    #[test]
    fn strf_adversarial_long_key_and_value() {
        let big_key = "x".repeat(10_000);
        let big_val = "y".repeat(10_000);
        let mut m: Map<String, Value> = HashMap::new();
        m.insert(big_key.clone(), Value::String(big_val.clone()));
        assert_eq!(strf(&m, &big_key), Some(big_val));
        assert_eq!(strf(&m, &"z".repeat(10_000)), None);
    }

    #[test]
    fn strf_hostile_caller_utf8_edge_cases() {
        let mut m: Map<String, Value> = HashMap::new();
        m.insert("☺".to_string(), Value::String("😀".to_string()));
        assert_eq!(strf(&m, "☺"), Some("😀".to_string()));
        assert_eq!(strf(&m, "❓"), None);
    }
}
