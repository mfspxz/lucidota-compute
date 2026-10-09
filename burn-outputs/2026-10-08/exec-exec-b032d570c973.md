# Burn execution exec-b032d570c973

- ts: 2026-10-08T20:41:32Z
- lane: nvidia
- task_id: task-46d2cb33761b
- kind: testgen_rs (round 7)
- objective: generate 6 unit tests for strf in audit.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: 38874293d3407c88
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 12904
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-b032d570c973"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-b032d570c973.txt

## Output excerpt

#[cfg(test)]
mod tests_strf {
    use super::{Map, Value, strf};

    #[test]
    fn test_strf_happy_path_found() {
        let mut e = Map::new();
        e.insert("key".to_string(), Value::String("value".to_string()));
        assert_eq!(strf(&e, "key"), Some("value".to_string()));
    }

    #[test]
    fn test_strf_happy_path_empty_string() {
        let mut e = Map::new();
        e.insert("key".to_string(), Value::String("".to_string()));
        assert_eq!(strf(&e, "key"), Some("".to_string()));
    }

    #[test]
    fn test_strf_happy_path_unicode() {
        let mut e = Map::new();
        e.insert("key".to_string(), Value::String("🦀 rust 🚀".to_string()));
        assert_eq!(strf(&e, "key"), Some("🦀 rust 🚀".to_string()));
    }

    #[test]
    fn test_strf_error_path_missing_key() {
        let e: Map<String, Value> = Map::new();
        assert_eq!(strf(&e, "absent"), None);
    }

    #[test]
    fn test_strf_error_path_non_string_value() {
        let mut e = Map::new();
        e.insert("num".to_string(), Value::Number(42.into()));
        e.insert("bool".to_string(), Value::Bool(true));
        e.insert("null".to_string(), Value::Null);
        e.insert("arr".to_string(), Value::Array(vec![]));
        e.insert("obj".to_string(), Value::Object(Map::new()));
        assert_eq!(strf(&e, "num"), None);
        assert_eq!(strf(&e, "bool"), None);
        assert_eq!(strf(&e, "null"), None);
        assert_eq!(strf(&e, "arr"), None);
        assert_eq!(strf(&e, "obj"), None);
    }

    #[test]
    fn test_strf_adversarial_large_input() {
        let big_key = "a".repeat(10_000);
        let big_val = "β".repeat(5_000);
        let mut e = Map::new();
        e.insert(big_key.clone(), Value::String(big_val.clone()));
        assert_eq!(strf(&e, &big_key), Some(big_val));
        // Ensure lookup with a similar but different key returns None
        let mut wrong_key = big_key;
        wrong_key.push('z');
        assert_eq!(strf(&e, &wrong_key), None);
    }
}
