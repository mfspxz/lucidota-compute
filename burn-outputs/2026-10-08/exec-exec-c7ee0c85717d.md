# Burn execution exec-c7ee0c85717d

- ts: 2026-10-08T21:18:37Z
- lane: nvidia
- task_id: task-a072f4d6f10c
- kind: testgen_rs (round 18)
- objective: generate 6 unit tests for str_field in model.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 406b975925a57c62
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=no, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 7800
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-c7ee0c85717d"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-c7ee0c85717d.txt

## Output excerpt

#[cfg(test)]
mod tests_str_field {
    use super::super::model::str_field;
    use serde_json::{Map, Value};

    #[test]
    fn happy_path_simple_string() {
        let mut m = Map::new();
        m.insert("name".to_string(), Value::String("Alice".to_string()));
        assert_eq!(str_field(&m, "name", 10), Ok("Alice".to_string()));
    }

    #[test]
    fn happy_path_empty_string() {
        let mut m = Map::new();
        m.insert("empty".to_string(), Value::String("".to_string()));
        assert_eq!(str_field(&m, "empty", 5), Ok("".to_string()));
    }

    #[test]
    fn happy_path_unicode_and_whitespace() {
        let mut m = Map::new();
        m.insert(
            "utf8".to_string(),
            Value::String("  🚀 こんにちは\n\t".to_string()),
        );
        assert_eq!(
            str_field(&m, "utf8", 0),
            Ok("  🚀 こんにちは\n\t".to_string())
        );
    }

    #[test]
    fn error_path_missing_key() {
        let m: Map<String, Value> = Map::new();
        assert_eq!(
            str_field(&m, "absent", 42),
            Err("line 42: missing required field \"absent\"".to_string())
        );
    }

    #[test]
    fn error_path_wrong_type() {
        let mut m = Map::new();
        m.insert("number".to_string(), Value::Number(123.into()));
        assert_eq!(
            str_field(&m, "number", 7),
            Err("line 7: missing required field \"number\"".to_string())
        );
    }

    #[test]
    fn adversarial_hostile_input() {
        // Key is empty string, value is null; line number is usize::MAX
        let mut m = Map::new();
        m.insert("".to_string(), Value::Null);
        assert_eq!(
            str_field(&m, "", usize::MAX),
            Err(format!(
                "line {}: missing required field {:?}",
                usize::MAX,
                ""
            ))
        );
    }
}
