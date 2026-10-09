# Burn execution exec-17b498cf3201

- ts: 2026-10-08T21:03:20Z
- lane: nvidia
- task_id: task-c8c1d03a6758
- kind: testgen_rs (round 13)
- objective: generate 6 unit tests for strf in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: a48707877b60c924
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 23988
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-17b498cf3201"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-17b498cf3201.txt

## Output excerpt

#[cfg(test)]
mod tests_strf {
    use super::*;
    use serde_json::{Value, Map};

    #[test]
    fn test_strf_returns_string_when_present() {
        let mut m = Map::new();
        m.insert("k".to_string(), Value::String("hello".to_string()));
        assert_eq!(strf(&m, "k"), "hello");
    }

    #[test]
    fn test_strf_returns_empty_when_key_missing() {
        let m = Map::new();
        assert_eq!(strf(&m, "missing"), "");
    }

    #[test]
    fn test_strf_returns_empty_when_value_not_string() {
        let mut m = Map::new();
        m.insert("num".to_string(), Value::Number(42.into()));
        m.insert("bool".to_string(), Value::Bool(true));
        m.insert("arr".to_string(), Value::Array(vec![]));
        m.insert("obj".to_string(), Value::Object(Map::new()));
        assert_eq!(strf(&m, "num"), "");
        assert_eq!(strf(&m, "bool"), "");
        assert_eq!(strf(&m, "arr"), "");
        assert_eq!(strf(&m, "obj"), "");
    }

    #[test]
    fn test_strf_error_path_empty_key() {
        let mut m = Map::new();
        m.insert("".to_string(), Value::String("value".to_string()));
        assert_eq!(strf(&m, ""), "value");
        assert_eq!(strf(&m, "nonexistent"), "");
    }

    #[test]
    fn test_strf_error_path_large_map() {
        let mut m = Map::new();
        for i in 0..10_000 {
            m.insert(format!("key{}", i), Value::String(format!("val{}", i)));
        }
        assert_eq!(strf(&m, "key5000"), "val5000");
        assert_eq!(strf(&m, "missing"), "");
    }

    #[test]
    fn test_strf_adversarial_huge_unicode_key() {
        let huge_key = "🧩".repeat(50_000); // large Unicode key
        let mut m = Map::new();
        m.insert(huge_key.clone(), Value::String("found".to_string()));
        m.insert("normal".to_string(), Value::String("norm".to_string()));
        assert_eq!(strf(&m, &huge_key), "found");
        assert_eq!(strf(&m, "normal"), "norm");
        assert_eq!(strf(&m, "absent"), "");
    }
}
