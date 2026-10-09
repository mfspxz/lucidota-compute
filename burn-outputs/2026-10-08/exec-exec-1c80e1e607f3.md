# Burn execution exec-1c80e1e607f3

- ts: 2026-10-08T20:55:54Z
- lane: nvidia
- task_id: task-150795f65880
- kind: testgen_rs (round 11)
- objective: generate 6 unit tests for str_field in model.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 1db4605775218a1e
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 24916
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-1c80e1e607f3"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-1c80e1e607f3.txt

## Output excerpt

#[cfg(test)]
mod tests_str_field {
    use super::*;
    use serde_json::{Map, Value};

    #[test]
    fn test_str_field_happy_simple() {
        let mut m = Map::new();
        m.insert("name".to_string(), Value::String("Alice".to_string()));
        assert_eq!(str_field(&m, "name", 5).unwrap(), "Alice");
        // CI check: verify correct string extraction
    }

    #[test]
    fn test_str_field_happy_empty() {
        let mut m = Map::new();
        m.insert("empty".to_string(), Value::String("".to_string()));
        assert_eq!(str_field(&m, "empty", 10).unwrap(), "");
        // CI check: empty string is accepted
    }

    #[test]
    fn test_str_field_happy_long() {
        let long = "x".repeat(10_000);
        let mut m = Map::new();
        m.insert("long".to_string(), Value::String(long.clone()));
        assert_eq!(str_field(&m, "long", 1).unwrap(), long);
        // CI check: handles large strings without panic
    }

    #[test]
    fn test_str_field_error_missing() {
        let m = Map::new();
        let err = str_field(&m, "missing", 3).unwrap_err();
        assert!(err.contains("line 3: missing required field \"missing\""));
        // CI check: missing field yields expected error message
    }

    #[test]
    fn test_str_field_error_wrong_type() {
        let mut m = Map::new();
        m.insert("num".to_string(), Value::Number(42.into()));
        let err = str_field(&m, "num", 7).unwrap_err();
        assert!(err.contains("line 7: missing required field \"num\""));
        // CI check: non-string value treated as missing
    }

    #[test]
    fn test_str_field_adversarial_line_number() {
        // Extremely large line number should not cause overflow or panic
        let mut m = Map::new();
        m.insert("key".to_string(), Value::String("value".to_string()));
        let res = str_field(&m, "key", usize::MAX);
        assert_eq!(res.unwrap(), "value");
        // CI check: function works with max usize line number
    }

    #[test]
    fn test_str_field_adversarial_no_panic() {
        // Ensure function never panics on any JSON value
        use std::panic::catch_unwind;
        let mut m = Map::new();
        m.insert("weird".to_string(), Value::Bool(true));
        let result = catch_unwind(|| str_field(&m, "weird", 0));
        assert!(result.is_ok()); // no panic
        let err = result.unwrap().unwrap_err();
        assert!(err.contains("line 0: missing required field \"weird\""));
        // CI check: no panic, proper error for wrong type
    }
}
