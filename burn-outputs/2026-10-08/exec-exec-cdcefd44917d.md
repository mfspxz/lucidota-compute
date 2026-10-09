# Burn execution exec-cdcefd44917d

- ts: 2026-10-08T20:46:00Z
- lane: nvidia
- task_id: task-cf4e30a5410a
- kind: testgen_rs (round 8)
- objective: generate 6 unit tests for str_field in model.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 812c9e0b1be89a20
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 15668
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-cdcefd44917d"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-cdcefd44917d.txt

## Output excerpt

#[cfg(test)]
mod tests_str_field {
    use super::*;
    use serde_json::{Map, Value};

    #[test]
    fn happy_path_normal() {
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
    fn happy_path_long_string() {
        let long = "x".repeat(10_000);
        let mut m = Map::new();
        m.insert("long".to_string(), Value::String(long.clone()));
        assert_eq!(str_field(&m, "long", 1), Ok(long));
    }

    #[test]
    fn error_path_missing_key() {
        let m: Map<String, Value> = Map::new();
        let err = str_field(&m, "missing", 7).unwrap_err();
        assert!(err.contains("line 7: missing required field \"missing\""));
    }

    #[test]
    fn error_path_wrong_type() {
        let mut m = Map::new();
        m.insert("num".to_string(), Value::Number(42.into()));
        let err = str_field(&m, "num", 3).unwrap_err();
        assert!(err.contains("line 3: missing required field \"num\""));
    }

    #[test]
    fn adversarial_null_and_hostile_line() {
        let mut m = Map::new();
        m.insert("null".to_string(), Value::Null);
        let err = str_field(&m, "null", 0).unwrap_err();
        assert!(err.contains("line 0: missing required field \"null\""));
        // Ensure no panic with huge line number
        let err2 = str_field(&m, "null", usize::MAX).unwrap_err();
        assert!(err2.contains("line"));
    }
}
