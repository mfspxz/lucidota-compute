# Burn execution exec-be2da3288b95

- ts: 2026-10-08T20:42:46Z
- lane: nvidia
- task_id: task-423711b9a201
- kind: testgen_rs (round 7)
- objective: generate 6 unit tests for str_field in model.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: cc9008e1a80b128b
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 14449
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-be2da3288b95"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-be2da3288b95.txt

## Output excerpt

#[cfg(test)]
mod tests_str_field {
    use super::*;
    use serde_json::{Map, Value};

    #[test]
    fn test_happy_path_normal() {
        let mut m = Map::new();
        m.insert("name".to_string(), Value::String("Alice".to_string()));
        assert_eq!(str_field(&m, "name", 10).unwrap(), "Alice");
    }

    #[test]
    fn test_happy_path_empty_string() {
        let mut m = Map::new();
        m.insert("empty".to_string(), Value::String("".to_string()));
        assert_eq!(str_field(&m, "empty", 5).unwrap(), "");
    }

    #[test]
    fn test_happy_path_special_chars() {
        let mut m = Map::new();
        m.insert("weird".to_string(), Value::String("😀 \n\t".to_string()));
        assert_eq!(str_field(&m, "weird", 1).unwrap(), "😀 \n\t");
    }

    #[test]
    fn test_error_missing_field() {
        let m = Map::new();
        let err = str_field(&m, "missing", 42).unwrap_err();
        assert!(err.contains("line 42: missing required field \"missing\""));
    }

    #[test]
    fn test_error_wrong_type() {
        let mut m = Map::new();
        m.insert("num".to_string(), Value::Number(123.into()));
        let err = str_field(&m, "num", 7).unwrap_err();
        assert!(err.contains("line 7: missing required field \"num\""));
    }

    #[test]
    fn test_adversarial_null_bytes_in_string() {
        let weird = String::from_utf8(vec![0x41, 0x00, 0x42]).unwrap(); // "A\\0B"
        let mut m = Map::new();
        m.insert("weird".to_string(), Value::String(weird.clone()));
        let result = str_field(&m, "weird", 99).unwrap();
        assert_eq!(result, weird);
    }
}
