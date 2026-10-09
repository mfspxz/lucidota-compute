# Burn execution exec-408177c8eb69

- ts: 2026-10-08T20:59:50Z
- lane: nvidia
- task_id: task-7505567d1303
- kind: testgen_rs (round 12)
- objective: generate 6 unit tests for strf in main.rs
- task_class: code_generation value: 0.75
- governor_chosen: nvidia/nvidia-nim-hosted@hosted-2026-10-07
- strategy: cascade
- decision_hash: dd88ae78fb37a295
- decision_reason: chose nvidia/nvidia-nim-hosted@hosted-2026-10-07: priority=P2, effective_quality=1.000 (nemotron-3-sup: quality 1.0 x reliability 1.0 = 1.000), waste_avoidance=yes, strategy=cascade, policy=gov-1.1
- preference_outcome: none
- executed_on: nvidia-nim-hosted
- status: success latency_ms: 11994
- verification: {"method": "output_present", "passed": true, "status": "success", "execution_id": "exec-408177c8eb69"}
- raw_output_ref: /home/hatch/workspace/compute/raw/exec-408177c8eb69.txt

## Output excerpt

#[cfg(test)]
mod tests_strf {
    use super::*;
    use serde_json::{json, Map, Value};

    #[test]
    fn test_strf_happy_string_present() {
        let mut m: Map<String, Value> = Map::new();
        m.insert("name".to_string(), json!("Alice"));
        assert_eq!(strf(&m, "name"), "Alice");
    }

    #[test]
    fn test_strf_happy_empty_string_value() {
        let mut m: Map<String, Value> = Map::new();
        m.insert("empty".to_string(), json!(""));
        assert_eq!(strf(&m, "empty"), "");
    }

    #[test]
    fn test_strf_happy_boundary_unicode() {
        let mut m: Map<String, Value> = Map::new();
        m.insert("unicode".to_string(), json!("🦀∀∑"));
        assert_eq!(strf(&m, "unicode"), "🦀∀∑");
    }

    #[test]
    fn test_strf_error_non_string_returns_empty() {
        let mut m: Map<String, Value> = Map::new();
        m.insert("num".to_string(), json!(42));
        m.insert("bool".to_string(), json!(true));
        m.insert("arr".to_string(), json!(vec![1, 2, 3]));
        m.insert("obj".to_string(), json!({"inner": "value"}));
        assert_eq!(strf(&m, "num"), "");
        assert_eq!(strf(&m, "bool"), "");
        assert_eq!(strf(&m, "arr"), "");
        assert_eq!(strf(&m, "obj"), "");
    }

    #[test]
    fn test_strf_error_key_missing_returns_empty() {
        let m: Map<String, Value> = Map::new();
        assert_eq!(strf(&m, "absent"), "");
    }

    #[test]
    fn test_strf_adversarial_hostile_inputs() {
        // Extremely long key and value
        let long_key = "k".repeat(10_000);
        let long_val = "v".repeat(10_000);
        let mut m: Map<String, Value> = Map::new();
        m.insert(long_key.clone(), json!(long_val.clone()));
        assert_eq!(strf(&m, &long_key), long_val);
        // Key with weird Unicode (zero‑width joiner, etc.)
        let zwj = "\u{200D}";
        let mut m2: Map<String, Value> = Map::new();
        m2.insert(zwj.to_string(), json!(zwj));
        assert_eq!(strf(&m2, zwj), zwj);
        // Ensure no panic on empty map with any key
        let empty: Map<String, Value> = Map::new();
        assert_eq!(strf(&empty, "\0"), ""); // null byte in &str is impossible; this is a literal "\\0" two chars
    }
}
