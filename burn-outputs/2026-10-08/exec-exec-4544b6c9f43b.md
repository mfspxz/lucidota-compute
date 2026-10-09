# Burn execution exec-4544b6c9f43b

- ts: 2026-10-08T20:20:19Z
- lane: nvidia
- task_id: task-f932cb123e34
- kind: testgen_rs (round 0)
- objective: generate 6 unit tests for str_field in model.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: d64bb4c7bcf1f282
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 23970
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-4544b6c9f43b"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-4544b6c9f43b.txt

## Output excerpt

#[cfg(test)]
mod tests_str_field {
    use super::*;
    use serde_json::{Map, Value};

    #[test]
    fn test_str_field_happy_basic() {
        let mut m = Map::new();
        m.insert("name".to_string(), Value::String("Alice".to_string()));
        assert_eq!(str_field(&m, "name", 10), Ok("Alice".to_string()));
    }

    #[test]
    fn test_str_field_happy_empty() {
        let mut m = Map::new();
        m.insert("empty".to_string(), Value::String("".to_string()));
        assert_eq!(str_field(&m, "empty", 5), Ok("".to_string()));
    }

    #[test]
    fn test_str_field_happy_whitespace() {
        let mut m = Map::new();
        m.insert("ws".to_string(), Value::String("  \t\n".to_string()));
        assert_eq!(str_field(&m, "ws", 7), Ok("  \t\n".to_string()));
    }

    #[test]
    fn test_str_field_error_missing() {
        let m: Map<String, Value> = Map::new();
        assert_eq!(
            str_field(&m, "missing", 42),
            Err("line 42: missing required field \"missing\"".to_string())
        );
    }

    #[test]
    fn test_str_field_error_wrong_type() {
        let mut m = Map::new();
        m.insert("num".to_string(), Value::Number(123.into()));
        assert_eq!(
            str_field(&m, "num", 99),
            Err("line 99: missing required field \"num\"".to_string())
        );
    }

    #[test]
    fn test_str_field_adversarial_unicode_and_long_key() {
        let key = "🦀🚀".repeat(100);
        let mut m = Map::new();
        m.insert(key.clone(), Value::String("value😀".to_string()));
        assert_eq!(str_field(&m, &key, 1), Ok("value😀".to_string()));

        let mut m2 = Map::new();
        m2.insert("null".to_string(), Value::Null);
        assert_eq!(
            str_field(&m2, "null", 2),
            Err("line 2: missing required field \"null\"".to_string())
        );
    }
}
