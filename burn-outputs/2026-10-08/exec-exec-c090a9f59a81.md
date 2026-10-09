# Burn execution exec-c090a9f59a81

- ts: 2026-10-08T20:29:50Z
- lane: nvidia
- task_id: task-d9943f6a613c
- kind: testgen_rs (round 3)
- objective: generate 6 unit tests for str_field in model.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 5eed59d789e4a58d
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14476
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-c090a9f59a81"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-c090a9f59a81.txt

## Output excerpt

#[cfg(test)]
mod tests_str_field {
    use crate::model::str_field;
    use serde_json::{Map, Value};

    #[test]
    fn happy_path_present_string() {
        let mut m = Map::new();
        m.insert("name".to_string(), Value::String("Alice".to_string()));
        let res = str_field(&m, "name", 42);
        assert_eq!(res, Ok("Alice".to_string()));
    }

    #[test]
    fn happy_path_empty_string() {
        let mut m = Map::new();
        m.insert("empty".to_string(), Value::String("".to_string()));
        let res = str_field(&m, "empty", 7);
        assert_eq!(res, Ok("".to_string()));
    }

    #[test]
    fn happy_path_boundary_line_number() {
        let mut m = Map::new();
        m.insert("k".to_string(), Value::String("v".to_string()));
        // line number should appear only in error, not affect success
        let res = str_field(&m, "k", 0);
        assert_eq!(res, Ok("v".to_string()));
        let res2 = str_field(&m, "missing", 999);
        assert_eq!(res2, Err("line 999: missing required field \"missing\"".to_string()));
    }

    #[test]
    fn error_path_missing_field() {
        let m = Map::new();
        let res = str_field(&m, "foo", 10);
        assert_eq!(res, Err("line 10: missing required field \"foo\"".to_string()));
    }

    #[test]
    fn error_path_wrong_type() {
        let mut m = Map::new();
        m.insert("num".to_string(), Value::Number(123.into()));
        let res = str_field(&m, "num", 5);
        assert_eq!(res, Err("line 5: missing required field \"num\"".to_string()));
    }

    #[test]
    fn adversarial_unicode_and_long_key() {
        let mut m = Map::new();
        // Unicode key with emoji and whitespace
        let key = "🔑_key_🚀";
        m.insert(key.to_string(), Value::String("😀👍".to_string()));
        let res = str_field(&m, key, 123);
        assert_eq!(res, Ok("😀👍".to_string()));

        // Extremely long key (should still work)
        let long_key = "a".repeat(10_000);
        m.insert(long_key.clone(), Value::String("value".to_string()));
        let res2 = str_field(&m, &long_key, 456);
        assert_eq!(res2, Ok("value".to_string()));
    }
}
