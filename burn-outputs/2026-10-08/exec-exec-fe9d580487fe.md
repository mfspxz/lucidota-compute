# Burn execution exec-fe9d580487fe

- ts: 2026-10-08T20:40:15Z
- lane: nvidia
- task_id: task-46ddbf99cca7
- kind: testgen_rs (round 6)
- objective: generate 6 unit tests for strf in context.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 9712301eeb2b4078
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14829
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-fe9d580487fe"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-fe9d580487fe.txt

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
    fn strf_returns_empty_when_key_missing() {
        let m = Map::new();
        assert_eq!(strf(&m, "missing"), "");
    }

    #[test]
    fn strf_returns_empty_when_value_not_string() {
        let mut m = Map::new();
        m.insert("num".to_string(), Value::Number(serde_json::Number::from(42)));
        assert_eq!(strf(&m, "num"), "");
        m.insert("obj".to_string(), Value::Object(Map::new()));
        assert_eq!(strf(&m, "obj"), "");
        m.insert("arr".to_string(), Value::Array(vec![]));
        assert_eq!(strf(&m, "arr"), "");
        m.insert("bool".to_string(), Value::Bool(true));
        assert_eq!(strf(&m, "bool"), "");
        m.insert("null".to_string(), Value::Null);
        assert_eq!(strf(&m, "null"), "");
    }

    #[test]
    fn strf_handles_empty_key() {
        let mut m = Map::new();
        m.insert("".to_string(), Value::String("empty_key".to_string()));
        assert_eq!(strf(&m, ""), "empty_key");
        let m2 = Map::new();
        assert_eq!(strf(&m2, ""), "");
    }

    #[test]
    fn strf_is_unaffected_by_large_map() {
        let mut m = Map::new();
        for i in 0..10_000 {
            m.insert(format!("key{}", i), Value::String(format!("val{}", i)));
        }
        assert_eq!(strf(&m, "key5000"), "val5000");
        assert_eq!(strf(&m, "nonexistent"), "");
    }

    #[test]
    fn strf_resists_hostile_input() {
        let mut m = Map::new();
        let long_key = "a".repeat(1_000_000);
        m.insert(long_key.clone(), Value::String("found".to_string()));
        m.insert("normal".to_string(), Value::String("norm".to_string()));
        assert_eq!(strf(&m, &long_key), "found");
        assert_eq!(strf(&m, "normal"), "norm");
        let fake = "b".repeat(1_000_000);
        assert_eq!(strf(&m, &fake), "");
    }
}
