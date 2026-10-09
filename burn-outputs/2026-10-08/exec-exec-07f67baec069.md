# Burn execution exec-07f67baec069

- ts: 2026-10-08T21:11:03Z
- lane: nvidia
- task_id: task-a217dc86a9a9
- kind: testgen_rs (round 16)
- objective: generate 6 unit tests for strf in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 16de0cf516aa2a6c
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 23629
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-07f67baec069"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-07f67baec069.txt

## Output excerpt

#[cfg(test)]
mod tests_strf {
    use super::*;
    use std::collections::HashMap;

    #[test]
    fn strf_happy_path() {
        let mut m = Map::new();
        m.insert("foo".to_string(), Value::String("bar".to_string()));
        assert_eq!(strf(&m, "foo"), Some("bar".to_string()));
    }

    #[test]
    fn strf_boundary_missing_key() {
        let mut m = Map::new();
        m.insert("foo".to_string(), Value::String("bar".to_string()));
        assert_eq!(strf(&m, "baz"), None);
    }

    #[test]
    fn strf_boundary_non_string_value() {
        let mut m = Map::new();
        m.insert("num".to_string(), Value::Number(42.into()));
        assert_eq!(strf(&m, "num"), None);
    }

    #[test]
    fn strf_boundary_empty_string() {
        let mut m = Map::new();
        m.insert("empty".to_string(), Value::String("".to_string()));
        assert_eq!(strf(&m, "empty"), Some("".to_string()));
    }

    #[test]
    fn strf_error_path_null() {
        let mut m = Map::new();
        m.insert("null".to_string(), Value::Null);
        assert_eq!(strf(&m, "null"), None);
    }

    #[test]
    fn strf_adversarial_hostile_input() {
        let mut m = Map::new();
        m.insert("normal".to_string(), Value::String("value".to_string()));
        let huge_key = "x".repeat(1_000_000);
        // Should not panic and must return None for absent key
        assert_eq!(strf(&m, &huge_key), None);
    }
}
